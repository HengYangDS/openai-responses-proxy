# Proposal

## Why

Task 12.5 of `terminal-product-convergence` left four lifecycle failures
open, each to be closed by a test that injects it (git object
`b0d85050:openspec/changes/terminal-product-convergence/tasks.md`): a kill of
a running `install`, `rollback` or `reload` on the built executable, followed
by `recover`; a failed write, replace or `fsync` of the journal and of the
selector, and a full disk; the liveness check for a live process with another
start time; and a journal with an unknown state. Its acceptance is bounded
failure and exact recovery, without data or host pollution. No test injects
any of them today.

An exploratory run on 2026-12-09 failed each durable write of a fresh
installation, an upgrade and a reverse rollback in turn, once and as a full
disk, and then ran recovery with the space restored. Two gaps make the
installation unrecoverable by the product itself:

- When the first journal write fails, the transaction root is left without a
  journal. `recover` and `install` both refuse it as invalid evidence, so the
  operator must delete product state by hand. By the code's order, a kill
  between the root's creation and that write leaves the same state.
- When the disk fills while the candidate is being written, the cleanup
  cannot write its terminal journal either. The journal stays `prepared`
  beside the transaction's own rollback directory, which `recover` refuses as
  unowned content. By the code's order, a kill in the same window leaves the
  same refusal, and also a partly written candidate generation that nothing
  removes.

Every failed write also reaches the command line as `internal_error`
("product command failed unexpectedly"), with no name for what failed. Every
other write point recovered exactly in that run: to the state before the
transaction, or to the finalized candidate.

## What Changes

- Tests inject each failure that task 12.5 names: every failure phase of the
  atomic write primitive; a failure at each durable write of a fresh
  installation, an upgrade and a reverse rollback, once and as a full disk,
  followed by recovery; a stale temporary file of a killed write; a live
  process with another start time; a journal with an unknown state; and a
  kill of `install`, `rollback` and `reload` on the released executable,
  followed by `recover`.
- The atomic write primitive names its failure as a lifecycle error with the
  operating-system error number, and removes the stale temporary files that a
  killed earlier write of the same file left.
- A transaction's journal is its claim: it is written before any other
  effect, so a failed or interrupted begin leaves either nothing or a
  prepared journal alone.
- Recovery closes every state that a prepared transaction's own writer can
  leave: its rollback directory, the command snapshot whose digest the journal
  records, and the candidate files whose digests it records, with their stale
  temporary files. Any other content is still refused before any change.
- The journal is written through one owner instead of five direct writers.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-upgrade`: recovery closes a prepared transaction's own content,
  and a new requirement makes a failed or interrupted lifecycle write bounded
  and exactly recoverable.
- `process-ownership`: liveness observation states that a live process with
  another creation time is not the captured generation.

## Impact

Product code in `lifecycle/owned_files.py`, `lifecycle/records.py` and
`lifecycle/transaction/`, with unit tests under `tests/lifecycle/` and native
tests under `tests/release/lifecycle/`. The unit tests run in the ETHOS full
proof's python-matrix gate. The native kill tests run only in `nox -s release`
against a built executable, which this Change runs locally under a host
ticket; the full proof does not run them. Hosted CI, publication,
installation and runtime acceptance on the owner's host are untouched, and
this Change claims no result on them. Out of scope: native supervision
declarations written outside a transaction (their stale temporary files are
removed by their next write, as every owned file's are), failures of
directory creation or removal, and any change to the journal schema or the
public recovery results.
