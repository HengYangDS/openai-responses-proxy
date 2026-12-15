## MODIFIED Requirements

### Requirement: The proxy owns no ordinary concurrency limit

The proxy SHALL NOT serialize an upstream origin, queue ordinary traffic, or own
a fixed or configurable ordinary-request concurrency ceiling. Codex owns
per-session concurrency and each provider owns its actual quota. Each request
SHALL check its upstream origin's cooldown before remote I/O. HTTP 429 SHALL remain
terminal for the current request and SHALL NOT introduce an upstream retry.
Active-request accounting exists only for lifecycle handoff and observation.

#### Scenario: Concurrent requests target one provider route

- **WHEN** two Responses requests overlap on the same upstream origin
- **THEN** neither request waits in a proxy-owned concurrency queue
- **AND** both may perform upstream I/O unless that origin's cooldown is active.

#### Scenario: Different provider routes overlap

- **WHEN** Responses requests overlap on two different upstream origins
- **THEN** both can perform upstream I/O concurrently
- **AND** neither an origin-level nor process-wide ordinary admission slot or
  queue exists.

#### Scenario: One request establishes cooldown

- **WHEN** a later request arrives after a preceding request recorded a
  rate-limit cooldown for the same upstream origin
- **THEN** the later request receives the existing local HTTP 429 response
- **AND** the proxy makes no upstream call for that later request
- **AND** it reads and projects no request body.

#### Scenario: A cooling origin refuses before the body is read

- **WHEN** a Responses request names an origin with an active cooldown and
  carries a body that the proxy would otherwise read, project or refuse by
  framing
- **THEN** the client receives the cooldown refusal
- **AND** no request body byte is read or projected.

#### Scenario: A lifecycle transition is in progress

- **WHEN** an upgrade, rollback or reload hands the listener off
- **THEN** new Responses are admitted and counted as at any other time
- **AND** active-request accounting stays an observation and never becomes a
  traffic limit.
