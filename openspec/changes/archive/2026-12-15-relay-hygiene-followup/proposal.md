## Why

The whole-repository audit of 2026-12-15 read the relay data plane end to end and found a handful
of small defects in admission order, dead state and log arithmetic. None of them corrupts a
response, and each costs work, clarity or a wrong number in the log at the moment an operator is
reading it. Three observations the audit also raised are withdrawn on evidence: the cooldown cache's
bounded sort, the setting readers' boolean checks and the connection-pool branch shape are each a
contract that the current code and tests pin.

Three further audit observations are not fixed here because the accepted specification already
owns the behaviour: the proxy owns no ordinary concurrency ceiling, a non-stream success is
bounded at eight MiB, and HTTPS verifies against the selected packaged trust store. Changing any
of them is a product decision of its own, and this change leaves them as they are.

## What Changes

- A Responses request checks its upstream origin's cooldown before it reads or projects the
  request body. During an active cooldown the client receives the local rate-limit or
  unavailability refusal without the proxy parsing a body of up to 64 MiB, and a request whose
  body is also malformed is answered by the cooldown rather than by the framing refusal. Both
  refusals close the connection, since the body was never read.
- The upstream attempt loop no longer carries a request field and a branch that nothing assigns
  or returns: the accepted outcome of an HTTP error cannot occur.
- A transport failure that follows an input recovery computes its one error code once, instead
  of rebuilding the same value behind the same condition twice.
- The transient-retry budget is explained in one place, and the retry log line names the transient
  retries used against the retry ceiling it compares against.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `provider-portable-responses`: a cooling upstream origin refuses a Responses request before the
  proxy reads or projects its body.

## Impact

- Product code under `relay/` and tests under `tests/relay/`. No public grammar, status field,
  error code or counter name changes. One operational log line changes the denominator of its
  attempt field, and two refusals now close the connection. A cooldown refusal also precedes the
  `responses_received`, `request_sanitized`, `large_request` and sanitization records, so those
  denominators no longer include it.
- A request that is both malformed and aimed at a cooling origin now receives the cooldown
  refusal instead of the framing refusal. That order is stated in the capability spec.
- A release Change ships this as 8.0.10 after this Change lands.
