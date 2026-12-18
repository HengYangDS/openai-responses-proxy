## ADDED Requirements

### Requirement: Rollback verifies the running successor before mutation

`rollback` SHALL verify the running successor — a positive runtime PID that supports handoff, a
selected generation and captured listener ownership proven alive — before it writes the rollback
journal. A missing or unproved successor SHALL refuse before any mutation.

#### Scenario: The successor runtime cannot be proven before rollback

- **WHEN** the runtime snapshot is missing, lacks a positive PID, does not support handoff, or its
  listener generation cannot be captured and proven alive
- **THEN** rollback raises `InstallError` naming the missing verified running successor
- **AND** no rollback journal or transaction is written.

### Requirement: Native supervision commands are bounded

Every native tool subprocess call used by supervision and signature verification SHALL have a
bounded timeout. An expired deadline SHALL raise one `InstallError` naming the step and SHALL NOT
leave the raw `TimeoutExpired` or block unboundedly.

#### Scenario: A native tool does not finish in time

- **WHEN** `launchctl`, `plutil`, `systemctl` or `ssh-keygen` exceeds its timeout
- **THEN** the step raises one `InstallError` naming the command or step
- **AND** no `TimeoutExpired` escapes.
