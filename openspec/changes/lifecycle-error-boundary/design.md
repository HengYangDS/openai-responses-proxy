# Design

## Context

`docs/architecture/authority-and-runtime-boundary.md` and the `runtime-upgrade`
specification require lifecycle operations to end in a named `InstallError`
(`ProductError` with a code and a next command) or a classified state that a
later command can act on. A review of the lifecycle package found boundaries
where a damaged installation lets a raw exception escape, so a user gets a
traceback or a lifecycle error whose next step is `doctor` — which fails the
same way.

## Goals / Non-Goals

- Goal: every public lifecycle entry point converts operating-system, decode,
  type, archive and subprocess failures into one `InstallError` naming the
  file or step, or into the existing `invalid` / `degraded` /
  `recovery_required` state.
- Goal: `status` and `doctor` classify a corrupt selector or journal as
  `invalid` with a next step that can work.
- Goal: a failed preservation or rollback during failure handling reports both
  causes in one error.
- Non-goal: fail-closed process proofs, listener ownership and the rollback
  precondition (later phases of the same plan).
- Non-goal: any change to the CLI surface, storage layout, wire protocol or
  loopback boundary.

## Decisions

### D1 — One boundary rule instead of per-site exception lists

Each boundary catches the errors its own operation can raise and raises
`InstallError(detail, next_command=...)` through the existing `errors.py`
helpers (`os_error_detail`, `failure_summary`). No new exception hierarchy and
no new error module: `InstallError` is already the spec's lifecycle error, and
`os_error_detail` already prints the path and OS reason. A reader can check
each boundary against one rule: nothing except `InstallError` (or the declared
state) leaves the public function.

### D2 — `status` and `installed_names` classify selector failures as `invalid`

`control.status()` currently calls `generation.selected_context(ctx)` without
a guard, so a corrupt selector raises `InstallError` whose next command is
`doctor`, and `doctor` fails the same way. The selector read becomes a guarded
step that maps a decode, missing-file or missing-generation failure to the
existing `invalid` classification path (the same state `payload_transaction`
and `rollback_status` feed). `installed_names` catches the same selector
failure and returns false, as it already does for a missing selection. The
existing `invalid` contract names the read-only `status --json` next step,
which returns the classified result instead of failing the way `doctor` did;
the repair path for a payload the main specification treats as without a
selector is explicit uninstall followed by fresh installation.

### D3 — Trust anchor verified and hashed from one byte read

`artifact.admit()` passes `str(trust_anchor)` to `ssh-keygen` twice and then
re-reads the file to compute `trust_anchor_sha256`. A file changed between the
verification and the hash would bind a digest that was never verified. The
anchor is read once, that same byte string is hashed for `trust_anchor_sha256`
and is given to `ssh-keygen` (written to a temporary file or passed on stdin as
the existing `_verify_signature` supports), so the recorded digest is the one
that was verified. The existing key-format validation still runs on the same
bytes.

### D4 — Path and temporary-name validation at the owner

`owned_files.canonical_relative` rejects any path containing NUL. The
temporary-name parser bounds the PID digits to a length that fits a signed
64-bit integer and treats an out-of-range value, or an entry that vanished
between listing and `lstat`, as not one of this product's temporaries. Both
rules live in the existing validator and parser, so every caller gets them.

### D5 — Journal and manifest fields are type-checked before set membership or use

`records.py` checks `isinstance(state, str)` and `isinstance(phase, str)`
before membership tests; a non-string value is an invalid journal
(`InstallError` naming the journal). `completion._purged_release` and the
manifest readers validate field presence and type through the existing
`read_json_object` / manifest helper before indexing, so a missing key is one
`InstallError` naming the manifest. The dead file-set comparison and the
redundant string check in `projection.py` are removed; the manifest's file
inventory is compared through the one check that already runs.

### D6 — Projection restores the prior link on any failure after removal

`command.project()` validates the new path and creates parent directories
before removing the previous link, and on any failure after removal restores
the previous link, reporting both causes if the restore also fails. Temporary
cleanup never replaces the failure that left it. `restore()` converts an
`unlink` failure and a snapshot-directory failure into `InstallError`.

### D7 — Native supervision converts subprocess failure to `InstallError`

`_install_systemd` wraps `systemctl --user daemon-reload` and the macOS bootout
step wraps `plutil -lint` with `check=False`, and raises `InstallError` naming
the command and its exit status on a nonzero return. Directory creation in the
macOS bootout block is inside the same guarded block. `plistlib.loads` catches
`plistlib.InvalidFileException` (the superclass of the expat error) and raises
`InstallError` naming the plist.

### D8 — Failure handling reports both causes

`deployment/apply.py`: preserving the recovery record in the
`UnknownDeploymentOutcome`, successor-committed and predecessor-proof handlers
and the rollback inside the upgrade handler are each guarded against any
exception; the resulting error carries the original cause and the secondary
failure through the existing `failure_summary`. A combined rollback failure
keeps the original error's class, code and next command, as `closing_prepared`
does. The `_fresh_install` path already reports both; the upgrade path matches
it.

## Alternatives considered

- **One decorator on every public function that catches `Exception`.** It
  would hide programming errors (a `NameError` or a bad attribute) behind
  `InstallError` and make the next step wrong. Rejected: each boundary catches
  the errors its own operation raises.
- **Telling the user to reinstall on every invalid state.** Rejected: the
  existing `invalid` classification already names the repair action for the
  case; `doctor` is the wrong next step because it reads the same damaged
  selector.
- **Re-reading the trust anchor after verification and comparing.** Rejected:
  it still leaves a window and costs a second verification; reading once and
  using those bytes for both the verifier and the digest closes it.

## Risks / Trade-offs

- A boundary that catches too much would hide a real defect. Mitigated by
  catching the operation's documented exception types and naming the step.
- `status` reporting `invalid` instead of raising changes the exit path for a
  corrupt selector; the existing `invalid` contract and its tests define the
  expected fields.

## Rollback, evidence and boundaries

- Rollback is a revert of this Change; no stored format, wire contract or
  installed state changes.
- Evidence: the damaged-state test matrix under `tests/lifecycle/` and the
  supervision tests, plus the full proof.
- Boundaries: no change to release verification, the payload transaction
  precondition, listener ownership or the loopback proxy.
