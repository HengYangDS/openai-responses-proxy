## ADDED Requirements

### Requirement: A handoff child stop proves the runtime process exited

Stopping a handoff child SHALL signal the child's process group while its
launcher is unreaped, and SHALL report the stop as confirmed only when the
launcher and the runtime PID announced at `started` are both gone. A runtime
PID that cannot be observed SHALL NOT count as exited.

#### Scenario: The launcher exits while the runtime lives

- **WHEN** the handoff child's launcher has exited and the runtime PID it
  announced still runs
- **THEN** terminate or kill signals the child's process group
- **AND** the stop is confirmed only after the runtime PID is gone.

#### Scenario: The runtime PID cannot be observed

- **WHEN** the runtime PID cannot be read as exited or alive
- **THEN** the stop is not confirmed.

#### Scenario: Both processes exit within the bound

- **WHEN** the launcher and the runtime PID both exit within the bound after
  the signal
- **THEN** the stop is confirmed without escalation.

### Requirement: A retiring parent refuses a second handoff

A parent whose handoff recorded the outcome `finalized` SHALL refuse a later
handoff request with HTTP 409 and the error `handoff_in_progress` and SHALL NOT
return its session to `idle`. A listener created by a handoff, whose session is
`finalized` with no outcome, SHALL begin its own handoff. The parent SHALL
record the `finalized` state and outcome together.

#### Scenario: A retry arrives on the retiring parent

- **WHEN** a handoff request arrives at a parent whose session outcome is
  `finalized`
- **THEN** the parent answers 409 with `handoff_in_progress`
- **AND** no child is started and the session stays `finalized`.

#### Scenario: A successor listener begins its own handoff

- **WHEN** a handoff request arrives at a listener whose session is `finalized`
  with no outcome
- **THEN** the listener resets its session to `idle` and begins the new handoff.

#### Scenario: A reader sees the finalized session

- **WHEN** a health or session read observes the parent after the commit
  succeeded
- **THEN** the state is `finalized` and the outcome is `finalized` together.

### Requirement: An unconfirmed abort stays recoverable

When a listener cannot confirm that an aborted handoff child exited, it SHALL
keep the child handle in its session and SHALL retry the stop at the next
handoff request before beginning a new one; the session SHALL return to `idle`
only after exit is confirmed.

#### Scenario: A later prepare completes an unconfirmed abort

- **WHEN** an abort is unconfirmed and a later handoff request arrives
- **THEN** the listener stops the same child again
- **AND** on confirmed exit it returns the session to `idle` and begins the
  new handoff.

#### Scenario: The later stop is still unconfirmed

- **WHEN** the later stop is again unconfirmed
- **THEN** the request is refused with 503 and `handoff_prepare_failed`
- **AND** the child handle remains in the session.

#### Scenario: A concurrent request arrives while the abort is retried

- **WHEN** a second handoff request arrives while the first request is
  stopping the retained child
- **THEN** the second request is refused with 409 and `handoff_in_progress`
- **AND** it does not reset or replace the session the first request owns.

### Requirement: A handoff outcome wait covers the commit worst case

A listener waiting for its handoff commit SHALL wait at least twice the
request timeout plus twice the child exit timeout, and SHALL log
`event=handoff_outcome_missing` when no outcome is recorded by then.

#### Scenario: A commit with a short timeout

- **WHEN** the request timeout is 0.1 seconds and the commit has recorded no
  outcome
- **THEN** the wait covers `2 * 0.1 + 2 * child exit timeout` seconds.

#### Scenario: No outcome is recorded

- **WHEN** the wait ends with no outcome
- **THEN** the listener logs `event=handoff_outcome_missing` with its session
  state.

### Requirement: Handoff and startup failures are logged

A handoff child that fails SHALL log `event=handoff_child_failed` with its
state and exception class. A listener that cannot bind its address SHALL log
`event=listener_bind_failed` and exit with code 2. A commit thread that cannot
start SHALL abort the prepared child, return the session to `idle` when exit is
confirmed, and answer 503 `handoff_prepare_failed`.

#### Scenario: The handoff child raises

- **WHEN** the handoff child fails while preparing, serving or finalizing
- **THEN** it logs `event=handoff_child_failed` with its state and exception
  class
- **AND** it exits with code 1.

#### Scenario: The listener cannot bind

- **WHEN** the listener address cannot be bound
- **THEN** the listener logs `event=listener_bind_failed`
- **AND** the process exits with code 2.

#### Scenario: The commit thread cannot start

- **WHEN** starting the commit thread raises `RuntimeError`
- **THEN** the prepared child is aborted
- **AND** the session returns to `idle` when exit is confirmed
- **AND** the request is answered 503 `handoff_prepare_failed`.

### Requirement: Payload identity treats unreadable inputs as named failures

The listener SHALL treat an unreadable or invalid selector or payload as no
committed payload rather than raising out of the control surface. The selector
SHALL require an integer `schema_version`, the candidate executable SHALL be
derived from the declared inventory, and an encoding failure SHALL raise
`PayloadDigestError`.

#### Scenario: A selector declares a boolean schema version

- **WHEN** the selector's `schema_version` is `true` or `1.0`
- **THEN** the selector is invalid.

#### Scenario: The selector cannot be resolved

- **WHEN** resolving the selected payload executable raises `ValueError` or
  `OSError`
- **THEN** the committed payload is reported as absent
- **AND** the control surface answers 409 rather than raising.

#### Scenario: A lone surrogate enters a digest input

- **WHEN** a selector or digest map contains a lone surrogate
- **THEN** `canonical_json` or the path aggregate raises `PayloadDigestError`.

### Requirement: Idle kept-alive connections are bounded and do not hold the handoff drain

An idle kept-alive connection SHALL time out after a bounded idle wait of 5
seconds and close quietly. A handler SHALL be counted active only from the
parsed request to the end of that request. The idle timeout SHALL stay armed
while the request line and headers are read and SHALL be cleared once the
request is parsed, before it is dispatched, so relay deadlines keep their own
derivation.

#### Scenario: An idle connection times out

- **WHEN** a kept-alive connection sends no request line within the idle wait
- **THEN** the listener closes the connection quietly
- **AND** no request failure is logged.

#### Scenario: An idle connection waits during a handoff drain

- **WHEN** a kept-alive connection is idle while the listener drains for a
  handoff
- **THEN** the connection is not counted as an active handler
- **AND** the drain does not wait on it.

#### Scenario: A client stalls before ending its headers

- **WHEN** a client sends a request line and then sends no more headers within
  the idle wait
- **THEN** the connection times out and is not counted as an active handler.

#### Scenario: A request is dispatched

- **WHEN** a request has been parsed
- **THEN** the connection timeout is `None` before the request is dispatched
- **AND** the handler is counted active until the request ends.
