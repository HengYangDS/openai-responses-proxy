# Proposal

## Why

A damaged installation can surface as an unhandled exception instead of a classified lifecycle state.
Several lifecycle boundaries let raw operating-system, decode, type and subprocess failures escape: a
corrupt generation selector makes `status` and `doctor` fail with a lifecycle error whose next step is
`doctor`, which fails the same way; a journal whose `state` is a JSON array raises `TypeError` instead of
reporting an invalid transaction; an installed manifest with invalid UTF-8 raises `UnicodeDecodeError`; a
corrupt compressed archive raises `zlib.error`; a malformed XML launch-agent plist raises `ExpatError`; a
failing `plutil -lint` or `systemctl --user daemon-reload` raises `CalledProcessError`.

A user with a damaged install gets a traceback and a next step that cannot work. The runtime-upgrade
specification already requires every failed or interrupted lifecycle operation to be one named lifecycle
error or a state (`invalid`, `degraded`, `recovery_required`) that a later command can act on.

## What Changes

- Every lifecycle boundary converts operating-system, decode, type and subprocess failures into one
  `InstallError` that names the file or step, instead of letting the raw exception escape: candidate
  read-back, release archive extraction, payload purge and manifest verification, journal field checks,
  handoff metadata, owned-file path validation, temporary-file scans, command projection and restoration,
  and the native supervision calls (`plutil`, `systemctl daemon-reload`).
- `status()` and `installed_names()` catch a corrupt generation selector and report an `invalid` state
  whose next step is not `doctor`.
- Validators reject a NUL in an owned relative path and treat an out-of-range PID in a temporary name, or
  a temporary that vanished during the scan, as not one of this product's temporaries; journal `state`
  and `phase` are type-checked before set membership; manifest fields are checked before use; a dead
  file-set comparison is removed.
- `project()` checks a foreign destination before removing the prior link and restores the prior link on
  every failure after removal; `restore()` converts its `unlink` and snapshot-directory failures.
- Signature verification hashes the trust anchor from the same bytes it gives `ssh-keygen`, and the
  prewarm failure names its exit code without exposing native stderr.
- An unknown handoff outcome or an upgrade failure still reports its original cause when preserving the
  recovery record or rolling back also fails.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-upgrade`: adds one requirement that a damaged or unreadable lifecycle input is reported as one
  lifecycle error or an `invalid` state, never an unhandled exception, and that `status` and `doctor`
  return a next step that works.

## Impact

- Product code: `lifecycle/` — `candidate.py`, `command.py`, `artifact.py`, `projection.py`, `records.py`,
  `owned_files.py`, `control.py`, `deployment/handoff.py`, `deployment/apply.py`,
  `transaction/completion.py`, `supervision/linux.py` and `supervision/macos.py`.
- Tests: the damaged-state matrix under `tests/lifecycle/` and the supervision tests.
- No change to the CLI surface, wire protocol, storage layout, provider routing or the loopback boundary.
  Fail-closed process proofs, listener ownership and the rollback precondition are out of scope (they are
  later phases of the same plan).
