## ADDED Requirements

### Requirement: Process proofs treat an unreadable observation as unproved

A process exit SHALL be proven only by `NoSuchProcess`, a zombie, a not-running process, or a
changed finite process generation. An unreadable process, a non-finite creation time or a failed
process-table enumeration SHALL raise one `InstallError` naming the step; it SHALL NOT be reported
as an exit, an absent process or an empty inventory.

#### Scenario: A captured process cannot be inspected

- **WHEN** liveness or exit observation of a captured process raises `AccessDenied` or `OSError`
- **THEN** the observation raises one `InstallError` reporting exit as unproved
- **AND** a wait refuses instead of returning a proven exit
- **AND** no caller treats the process as exited.

#### Scenario: The process table cannot be enumerated

- **WHEN** process inventory or listener discovery raises `AccessDenied` or `OSError`
- **THEN** the helper raises one `InstallError` naming the step
- **AND** it does not return an empty list that reads as absence.

#### Scenario: Termination finds the process already gone

- **WHEN** the PID to terminate no longer names the expected executable because it exited
- **THEN** termination reports a proven exit
- **AND** when the PID cannot be inspected it raises `InstallError` reporting exit as unproved.

### Requirement: Serving identity requires listener and process proofs together

`wait_for_serving_runtime` SHALL accept a runtime only when the PID it reports is the sole
verified listener on the port **and** is captured as the exact expected executable generation.
A process capture alone or a self-reported health identity alone SHALL NOT satisfy the proof.

#### Scenario: A candidate process does not own the listener

- **WHEN** the runtime snapshot reports a PID whose captured executable matches
- **AND** the verified listener set on the port is not exactly that PID
- **THEN** the wait does not accept the runtime
- **AND** it raises `InstallError` when the deadline expires.

### Requirement: The watchdog logs an invalid ownership refusal once

When runtime ownership is invalid, the watchdog SHALL log one refusal with
`reason=invalid_runtime_ownership` and SHALL NOT also log a deferred pending transaction for the
same observation.

#### Scenario: Runtime ownership is invalid on one check

- **WHEN** the watchdog's runtime context or ownership resolution raises `InstallError`
- **THEN** it logs the refusal once
- **AND** it does not start a listener or emit a `transaction_pending` line.
