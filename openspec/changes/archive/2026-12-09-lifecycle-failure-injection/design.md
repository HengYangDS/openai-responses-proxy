# Design

## Context

The lifecycle writes every durable file through one primitive,
`owned_files.write_bytes`: it creates a temporary file
`.<name>.tmp-<pid>-<uuid hex>` beside the target, writes, flushes, calls
`fsync`, replaces the target and unlinks the temporary file in `finally`. A
failure at any of those steps leaves the target's bytes unchanged and, while
the process lives, no temporary file; a kill can leave the temporary file.
The primitive lets the raw `OSError` through, which the command line reports
as `internal_error`.

A transaction begins by creating its root directory (`<install>.transaction`)
and then writing its `prepared` journal (`<install>.transaction.json`), which
records the candidate's file digests. `commit_projection` creates
`rollback/`, records the command snapshot's digest in the still `prepared`
journal, writes the snapshot and the candidate generation, prewarms it and
only then records `materialized`. Recovery of a `prepared` journal closes the
transaction only when the root holds nothing.

The exploratory run of 2026-12-09 (a throwaway test kept under the lane's
ignored `build/runtime/work/failure-injection-spike/`) failed `fsync` at
each durable write k with `ENOSPC`, either at k alone ("once") or from k on
("full disk"), then ran recovery with the space restored and the runtime that
health would show. A clean fresh installation and an upgrade each make 14
durable writes, a reverse rollback 10. Its findings:

| Failed write (fresh and upgrade; reverse) | `recover` after one failure                              | `recover` after a full disk                            |
| ----------------------------------------- | -------------------------------------------------------- | ------------------------------------------------------ |
| 1, the `prepared` journal                 | refused: journal missing                                 | refused: journal missing                               |
| 2 to 8; 2 to 4: commit                    | `not_required`: the command closed it, state as before   | refused: prepared transaction contains unowned content |
| 9 and 10; 5 and 6: activation             | `not_required`: the command rolled back, state as before | `rolled_back`, state as before                         |
| 11 to 14; 7 to 10: finalization           | `finalized`                                              | `finalized`                                            |

Every refusal also refuses `install`, so the operator must delete product
state by hand. By the code's order, which the run did not test, a kill at
the same points leaves the same journal and root, and a kill during the
candidate's materialization also leaves a partly written candidate generation
and, inside it, the temporary file of the blob being written. The
journal is written directly by five call sites: `records.write_journal`,
`commit_projection`, `complete_transaction`, `finish_cleanup` and `purge`.

What already holds: `owned_process_alive` compares the captured creation
time (`process.py`), and termination refuses a reused PID
(`test_captured_native_identity_rejects_pid_reuse`), but no test proves
liveness for a live process with another start time. `read_journal` rejects a
state outside the known ones, and `status`, `recover`, `install` and `reload`
turn that into `invalid` or `RecoveryStateError`; no test injects an unknown
state.

## Goals / Non-Goals

**Goals:** each failure of task 12.5 has a test that injects it; every
failed or interrupted lifecycle write fails as one named lifecycle error and
recovers, with the space back, to exactly the state before the transaction or
the finalized candidate, leaving no transaction, journal or temporary file.

**Non-Goals:** no journal schema change, no new public recovery result, no
change to native supervision or handoff, no recovery of failures in directory
creation or removal, and no fault-injection hook in product code.

## Decisions

### D1. Inject at the primitive's own calls with `pytest-mock`

`tool-survey` on 2026-12-09 found nothing installed that injects file-system
faults. Of the market tools, libfiu interposes system calls through a
preloaded library and has no Homebrew formula; macOS restricts that
interposition, and it would add a host install for a test. pyfakefs can
emulate a full disk but replaces the file system for the whole process, so the
primitive's no-follow opens, identity checks and real renames would no longer
be what runs, and it is a new dependency. `pytest-mock`, already locked,
patches the exact calls the primitive makes (`os.open`, the stream's write,
`os.fsync`, `Path.replace`) on the real file system. A counting injector
fails the k-th durable write once or from k on, which models a full disk:
writes fail while removal still works.

### D2. The transition test enumerates write points instead of naming them

One test runs each transition cleanly to count its durable writes, then for
every k fails write k (once, and from k on), runs recovery with the runtime
that health would show at that point, and compares the result with the state
before the transaction or the finalized candidate. New write points are
covered without editing the test; a catalog of named failure fixtures would
not be. Health is the prior listener's for a failure before the handoff and
the candidate's for a failure in finalization, as the deployment controller's
own order makes it.

### D3. The primitive names its failure

`write_bytes` turns an `OSError` from any of its steps into
`InstallError("owned file could not be written: <path relative to its root>
(OS error N)")`, with `errors.os_error_detail`, which carries only the error
number. Callers that already catch `InstallError` thereby see write failures
too: `_select_retention` records `recovery_required` when its selector write
fails, as it does for its other refusals. A label per caller was rejected: the
relative path already names the file, and labels would repeat at a dozen call
sites.

### D4. The journal is the claim

`begin` writes the `prepared` journal before anything else, and
`commit_projection` creates the transaction root with its `rollback`
directory. The lifecycle lock already serializes writers, and `status`
already treats a journal alone as a transaction, so the root's creation is no
longer needed as an exclusive claim; `read_journal` admits a `prepared`
journal whose root does not exist yet. A failed or interrupted begin then
leaves nothing or a `prepared` journal alone. The alternative, teaching
recovery that an empty root without a journal is the product's own residue,
keeps a window that the product can avoid and weakens the invalid-carrier
rule.

### D5. Recovery admits exactly what a prepared transaction can own

A transaction whose journal is still `prepared` never selected its candidate
nor changed the command, so recovery first requires the current selection to
equal the one the journal records as prior. It then admits, before any
change, a transaction root that may still be absent and otherwise holds at
most `rollback/` and the command snapshot whose digest the journal records,
and a candidate generation that holds the files the journal lists with their
digests, the directories that lead to them, and their stale temporary files. It closes the transaction as `closed` when no candidate
generation exists, and as `rolled_back` when one does, through the existing
terminal cleanup, which removes only listed files whose digests match. Any
other content is refused before the terminal journal is written, so the
whole transaction stays as it was. A reverse transition reuses the retained
predecessor, so its candidate is never removed.

### D6. One owner removes stale temporary files

`owned_files` owns the temporary name, so it also owns the rule for a stale
one: a regular file named `.<target name>.tmp-<pid>-<32 hex>` beside its
target whose process no longer exists. `write_bytes` removes those of its
target before writing it, `purge_owned_files` removes those of each listed
file it disposes of, and terminal cleanup removes those of the journal after
unlinking it. A temporary file whose process still runs is kept, so a writer
outside the lifecycle lock is never disturbed; a reused PID only delays the
removal to a later write.

### D7. One journal writer

`records` gains the single function that writes a journal object in the
canonical form `read_journal` accepts, and the four direct writers call it.
The failure naming of D3 and the stale-file removal of D6 then hold for
every journal write without repetition.

### D8. The native kill tests time the kill by the state they wait for

A test that kills the released executable cannot stop it at a line of code
without a hook in the product, which the non-goals exclude. Each test starts
the command, polls for the first state of the window it targets (the
candidate generation's directory for `install`, the reverse transaction's
journal for `rollback`, a successor listener for `reload`), sends `SIGKILL` and then runs `recover`. It asserts
the outcome that the state reached allows: the prior or the candidate
terminal state, byte for byte against the isolated root before the command or
the candidate's finalized shape, no transaction, no temporary file, the
service projections unchanged, and a serving listener. Because the instant of
the kill varies, these tests prove the windows they reach; the enumeration of
D2 proves every write point deterministically.

## Risks / Trade-offs

- [The full-disk model fails writes but not removals or directory creation]
  → A disk that also refuses `mkdir` fails before any journal exists or at
  `rollback/`, which D4 and D5 already close. A `mkdir` that fails there
  reaches the command as an internal error rather than a named lifecycle one;
  directory failures stay out of scope.
- [A prewarm child outlives a controller killed during prewarm] → Prewarm runs
  the candidate in a mode that exits by itself within its 120-second bound,
  and recovery's removal of candidate files does not depend on it having
  exited; this is not measured.
- [A reload killed after its handoff leaves native supervision unbound] → The
  existing requirement already makes a second `reload` rebind a serving
  installation; the native test records which state the kill reached.

## Review answers

One fresh independent review of `7849929d..ba2cef66` reports one Important
finding and seven Minor ones. Each is answered in code or here.

- **A kill inside `activate`'s selector write left a temporary file that
  recovery did not remove, so the next fresh install was refused** — fixed.
  `finish_cleanup` now removes what a killed write of the control root's own
  metadata left behind, the selector and the installed record, before it
  disposes of anything; a rolled-back fresh installation removes its root and
  a later install is not refused.
  `test_a_kill_inside_the_selector_write_leaves_nothing_that_refuses_an_install`
  fails before the change and passes after it.
- **A kill inside the first journal write left its temporary file beside the
  root, and `recover` reported `not_required` without removing it** — fixed.
  `recover` removes what a killed write of the journal left before it returns
  `not_required`;
  `test_a_kill_inside_the_first_journal_write_is_swept_by_recovery` covers
  it.
- **The command projection's temporary link cannot be swept** — answered
  here: the link lives in the user's command directory, outside every
  recovery root, and the next projection removes its own temporary. A killed
  one leaves an inert dangling link; the product sweeps only its own roots.
- **A reused PID turns a dead writer's temporary into refused content** —
  answered: the rule is fail-closed on purpose. The name embeds the dead
  writer's PID, so a false positive needs a foreign file with that exact
  name; the refusal ends when the reusing process exits, and no product
  command removes content it cannot prove dead.
- **D7 claimed a schema check that `store_journal` does not perform** — the
  sentence now says what the writer does: it writes the canonical form
  `read_journal` accepts.
- **D8 named the candidate directory as the rollback kill window** — the
  sentence now names the reverse transaction's journal, which the test waits
  for; the journal is written before the root, so the window is wider.
- **A `mkdir` failure still surfaces as an internal error** — the risks now
  name it; directory creation failures stay a declared exclusion.
- **The Node move changes the Linux arm64-musl provenance** — the Changelog
  now states that this platform moves from a source build to the
  unofficial-builds prebuilt.
