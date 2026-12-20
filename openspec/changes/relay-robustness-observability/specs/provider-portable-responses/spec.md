## ADDED Requirements

### Requirement: Runtime status reports the upstream resolver state

The runtime status SHALL report the upstream resolver state: the number of
resolver threads started, the thread limit, the lookups pending, and the
lookups that resolved or failed. A lookup outliving its waiters SHALL remain
counted as pending until its thread finishes.

#### Scenario: A lookup is pending

- **WHEN** a resolver lookup is waiting for the system resolver
- **THEN** `GET /healthz` reports `resolver` with `pending` above zero, the
  thread limit and the started-thread count
- **AND** the counters of resolved and failed lookups are present.

#### Scenario: No lookup is pending

- **WHEN** no resolver lookup is in flight
- **THEN** `GET /healthz` reports `resolver` with `pending` zero
- **AND** the resolved and failed counts cover every lookup that finished.

### Requirement: Read-timeout arming fails when no socket exposes a timeout

Arming the read timeout of an upstream response SHALL succeed or raise
`ReadTimeoutUnavailableError`; it SHALL NOT silently leave the socket without
its timeout when no candidate attribute path exposes `settimeout`. The deadline
tests SHALL drive a response created by the deadline opener so a changed
runtime attribute layout fails the test.

#### Scenario: A response socket exposes no timeout

- **WHEN** an upstream response's candidate socket attributes expose no
  `settimeout`
- **THEN** `set_read_timeout` raises `ReadTimeoutUnavailableError`
- **AND** the exchange treats it as a bounded failure rather than a successful
  read.

#### Scenario: A real stalled body

- **WHEN** an upstream response produced by the deadline opener stalls its
  body past the exchange deadline
- **THEN** the read ends at the deadline
- **AND** the test fails if the native response no longer exposes a timeout
  setter.

### Requirement: Blocked classification reads the structured error object

For an HTTP 400 response, the blocked classification SHALL be derived from the
decoded error object: `code` equal to `invalid_prompt` and a string `message`
starting with `Request blocked.`, the same condition request-changing recovery
uses. Raw byte matching on the error body SHALL NOT decide the class.

#### Scenario: A blocked error body contains whitespace

- **WHEN** an upstream 400 error body is JSON with spaces after colons and
  carries `code` `invalid_prompt` and a `Request blocked.` message
- **THEN** the failure is classified `blocked_invalid_prompt`.

#### Scenario: A body only mentions the blocked text

- **WHEN** an upstream 400 error body contains the words `invalid_prompt` and
  `request blocked` outside the structured error's code and message
- **THEN** the failure is not classified `blocked_invalid_prompt`.

### Requirement: A 400 that matches no request-changing recovery relays terminal

A recovery disposition SHALL name only a recovery the exchange can perform. An
HTTP 400 `invalid_payload` response SHALL have no retry disposition and SHALL
relay after one attempt like any other unmatched 400. Transport retries SHALL
compare the stage-adjusted attempt count against the same retry ceiling the
HTTP error path uses, and an accepted input-variant recovery SHALL be recorded
as input-variant acceptance, not as compaction acceptance, even when a
compaction stage ran earlier.

#### Scenario: A 400 invalid_payload relays once

- **WHEN** the upstream answers a Responses request with 400 and error code
  `invalid_payload`
- **THEN** the proxy relays that error without another upstream attempt.

#### Scenario: A compaction stage precedes a transport retry

- **WHEN** a compaction stage ran and the next upstream attempt meets a
  transport failure
- **THEN** the retry count and backoff index use the stage-adjusted attempt
  count
- **AND** the exchange stops at the same retry ceiling as the HTTP error path.

#### Scenario: Input-variant recovery follows a compaction stage

- **WHEN** a compaction stage ran and the upstream accepts an input-variant
  dialogue recovery
- **THEN** the accepted counter names input-variant dialogue recovery
- **AND** the compaction-accepted counter does not count it.

### Requirement: An unterminated SSE tail is forwarded only at a clean end

An SSE stream's buffered tail without a terminating blank line SHALL be
processed only when the upstream ended cleanly, and SHALL be forwarded with
its terminator. A tail left by a timeout, deadline, incomplete read or read
failure SHALL NOT be processed as an event. A generic read failure SHALL be
named `read_error` in the stream outcome detail.

#### Scenario: A clean end leaves an unterminated tail

- **WHEN** an upstream SSE stream ends cleanly with bytes buffered after the
  last complete event
- **THEN** the proxy processes that tail as one event
- **AND** the client receives it terminated by a blank line.

#### Scenario: A timeout leaves an unterminated tail

- **WHEN** an upstream SSE read times out with bytes buffered after the last
  complete event
- **THEN** the proxy does not process the buffered tail as an event
- **AND** the stream outcome names the timeout.

#### Scenario: A read fails with an unexpected error

- **WHEN** reading an upstream SSE stream raises an error that is not a timeout
  or an incomplete read
- **THEN** the stream outcome detail is `read_error`.

### Requirement: Catalog failures before commitment answer the deadline and log truncation

A catalog exchange SHALL answer an exchange deadline that expires before the
headers are committed with the catalog deadline failure (HTTP 504,
`catalog_deadline_exceeded`) under the configured failure-write budget. A
truncation after commitment — byte overflow, incomplete read or an unmet
declared length at end of body — SHALL log its bounded reason through the
body-failure log.

#### Scenario: The catalog deadline expires before headers

- **WHEN** the catalog upstream body stalls and the exchange deadline passes
  before the response headers are sent
- **THEN** the client receives HTTP 504 `catalog_deadline_exceeded`.

#### Scenario: The catalog body is truncated

- **WHEN** a committed catalog body ends by byte overflow, incomplete read or
  an unmet declared length
- **THEN** the proxy closes the connection without completion
- **AND** the log records the body failure with its reason (`overflow`,
  `incomplete_read` or `length_mismatch`).

### Requirement: Log redaction and file opening resist credential and link shapes

Log redaction SHALL cover an authorization or key header whose value carries a
`Basic` or `Bearer` scheme word and a quoted key or value, in addition to the
existing unquoted forms. The log file SHALL be opened without following a
symbolic link and with mode 0600 from creation.

#### Scenario: An authorization header carries Basic credentials

- **WHEN** a logged line contains `Authorization: Basic dXNlcjpwYXNz` or a
  quoted key such as `"api_key": "secret"`
- **THEN** the credential value is redacted.

#### Scenario: The log path is a symbolic link

- **WHEN** the log path names a symbolic link
- **THEN** opening the log fails without following the link
- **AND** the log write is best-effort and does not follow it.

### Requirement: Route port digits are bounded before parsing

Route resolution SHALL bound the significant digits of an explicit port before
converting it to an integer; a port longer than the maximum port's decimal
length SHALL be rejected as an invalid route.

#### Scenario: A port has five thousand digits

- **WHEN** a request targets an upstream authority with a 5000-digit port
- **THEN** route resolution refuses it as `upstream_route_invalid`
- **AND** no integer conversion error escapes the handler.

### Requirement: Admission-failure telemetry precedes the client write

On a framing rejection, the proxy SHALL record the rejection counter, failure
class and log line before writing the response to the client, so a client
close during the write does not drop them.

#### Scenario: The client closes during the rejection write

- **WHEN** a framing rejection is written and the client closes before the
  write completes
- **THEN** the rejection counter and failure class have been recorded
- **AND** the log holds the rejection line.
