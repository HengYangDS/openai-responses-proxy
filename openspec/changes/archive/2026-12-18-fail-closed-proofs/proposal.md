# Proposal

## Why

Several process-ownership proofs treat an unreadable observation as proof that a process exited
or is absent. `owned_process_alive` returns `False` on `AccessDenied` or `OSError`, and
`wait_for_exit` then reports a proven exit; `pids_naming_executable` and `listener_pids` return
an empty list when the process table cannot be enumerated; `terminate_executable` reports an
already-exited process as an unproved exit. `wait_for_serving_runtime` accepts an exact process
capture alone through an `or`, so a candidate process that does not own the port can still count
as the serving listener. `apply.rollback` writes its journal before it verifies the running
successor and can refuse only after mutation. Native supervision and signature subprocess calls
have no deadline, so a stuck tool blocks the lifecycle indefinitely. The watchdog logs an invalid
runtime ownership once as refused and a second time as a deferred transaction.

The `process-ownership` and `runtime-upgrade` specifications already require that an unproved
exit retains its failure and that ownership proofs are exact. These gaps let an install,
uninstall or rollback proceed on a proof that could not look.

## What Changes

- Split exit proof from liveness: only `NoSuchProcess`, a changed finite process generation, or a
  zombie proves exit. An unreadable process raises `InstallError` ("exit is unproved") and the
  wait refuses; a non-finite `create_time` is an invalid observation.
- Enumeration failures in the process inventory and listener discovery raise `InstallError`
  instead of returning an empty list. `pids_naming_executable` filters the inventory's own argv
  instead of re-reading each PID, and `pid_names_executable` raises `InstallError` when a PID
  cannot be inspected.
- `terminate_executable` reports a proven exit when the target PID is already gone, raises
  `InstallError` when it cannot inspect the PID, and returns `False` only when the PID is
  inspectable and names another program.
- `wait_for_serving_runtime` requires both the sole verified listener PID and the captured
  executable generation; the self-reported health identity alone never substitutes for listener
  proof.
- `apply.rollback` verifies the running successor — runtime identity, selected generation and
  captured listener ownership — before `begin_rollback_transaction`, and refuses without writing
  a journal when the successor is missing or unproved.
- Every native supervision and signature subprocess call has a bounded timeout; an expired
  deadline raises one `InstallError` naming the step.
- The watchdog logs an invalid runtime ownership once as refused and does not also log a pending
  transaction.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `process-ownership`: adds the unproved-observation contract, enumeration failures, termination
  outcomes, the dual serving-identity proof, and the single watchdog refusal log.
- `runtime-upgrade`: adds the rollback precondition before mutation and the bounded timeout on
  native commands.

## Impact

- Product code: `lifecycle/supervision/process.py`, `lifecycle/supervision/native_service.py`,
  `lifecycle/supervision/watchdog.py`, `lifecycle/supervision/macos.py`,
  `lifecycle/supervision/linux.py`, `lifecycle/deployment/apply.py`, `lifecycle/artifact.py`.
- Tests: `tests/lifecycle/supervision/`, `tests/lifecycle/deployment/installation/`,
  `tests/lifecycle/test_artifact.py`, and the handoff/cleanup tests that rely on the process
  predicates.
- No change to the CLI surface, wire protocol, storage layout or loopback boundary.
