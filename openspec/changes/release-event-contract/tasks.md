# Tasks

## 1. Deterministic release event contract

- [x] 1.1 In `tests/relay/test_input_recovery.py`, add `responses_released` to the expected event set of `test_recovery_transport_failure_is_terminal_without_normal_retry` and a bounded wait helper `_await_released_log` used in place of the immediate log read. Done when the test fails against the current read and passes after the change across repeated runs.
- [x] 1.2 Apply the due supply moves and record the reading; run the relay suite, then `mise run quick` and formatting/type checks. Done when all pass.
- [ ] 1.3 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
