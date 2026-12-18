# Tasks

## 1. Failing tests for fail-closed proofs

- [x] 1.1 Add tests under `tests/lifecycle/supervision/process/` that inject `psutil.AccessDenied` and `OSError` into `owned_process_alive`, `owned_process_exited`, `wait_for_exit`, `pid_names_executable`, `pids_naming_executable`, `listener_pids` and `terminate_executable`, and a non-finite `create_time`, and assert `InstallError` ("unproved") or refusal. Also cover a vanished process in `terminate_executable` returning proven exit and a PID naming another program returning `False`. Done when the new tests fail against the current code.
- [x] 1.2 Update the existing ownership and termination tests whose contract changes: enumeration failure now raises `InstallError`, `pids_naming_executable` no longer re-reads argv, and `terminate_executable` returns proven exit for an already-gone PID. Done when the updated tests fail against the current code where behavior changed.
- [x] 1.3 Add tests that `wait_for_serving_runtime` refuses a non-listener candidate process and accepts only when both the sole listener PID and the captured generation hold; update the lagging-inventory test to the new contract. Done when the new test fails against the current `or`.
- [x] 1.4 Add a test that `apply.rollback` refuses an unproved successor before `begin_rollback_transaction` writes a journal. Done when it fails against the current code.
- [x] 1.5 Add tests that each native supervision and signature subprocess call passes a bounded timeout and converts `TimeoutExpired` to `InstallError` naming the step, and that the watchdog logs the invalid-ownership refusal once without a deferred line. Done when they fail against the current code.

## 2. Implementation

- [x] 2.1 `lifecycle/supervision/process.py`: add `owned_process_exited`, make `owned_process_alive` and `wait_for_exit` raise on unproved observation, validate finite `create_time`, raise `InstallError` on inventory and listener enumeration failures, drop the argv re-read in `pids_naming_executable`, make `pid_names_executable` raise on unreadable PIDs, and return proven exit for a gone PID in `terminate_executable`. Done when 1.1 and 1.2 pass.
- [x] 2.2 `lifecycle/deployment/apply.py`: require both listener and capture proofs in `wait_for_serving_runtime`; verify the running successor in `rollback` before `begin_rollback_transaction`. Done when 1.3 and 1.4 pass.
- [x] 2.3 `lifecycle/supervision/macos.py`, `linux.py`, `lifecycle/artifact.py`: add bounded timeouts to every native subprocess call and convert expiry to `InstallError` naming the step. Done when 1.5 passes for these calls.
- [x] 2.4 `lifecycle/supervision/watchdog.py`: log the invalid runtime ownership refusal once. Done when 1.5's watchdog test passes.
- [x] 2.5 Update the `process-ownership` and `runtime-upgrade` specs and this Change's docs to match the implemented contract. Done when `openspec validate fail-closed-proofs --strict` passes.

## 3. Verification and closeout

- [x] 3.1 Run the lifecycle and supervision suites, then `mise run quick` and formatting/type checks. Done when all pass.
- [ ] 3.2 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
