# Relay hygiene follow-up after 8.0.9

## Context

- `relay/responses.relay` read the request body, parsed it, projected it and built the exchange
  before it asked `relay/cooldown` whether the upstream origin was cooling down. The origin is
  known from the path at `addressing.resolve`, before the body is read. A request that was refused
  by the cooldown therefore paid for a full read up to `request_body_max_bytes` (64 MiB by
  default) and a JSON parse and re-encode.
- `relay/exchange.Exchange.response` was declared and never assigned. `_http_error` returns only
  `retry` or `terminal`, so `open_upstream`'s `accepted` branch and the field it read could not
  occur.
- `_transport_error` computed the recovery error code as `kind`, then `code`, then prefixed `code`
  a second time behind the same `used_capacity_recovery` condition.
- `cooldown.remember_failure` sorts every live key by expiry after each recorded failure to drop
  the oldest. The cache is bounded at 1,024 keys and the sort runs under the lock that every
  request's cooldown check also takes.
- The transient-retry decision subtracts `response_failed_stages` from the loop's attempt index,
  so compaction attempts do not spend the transient budget while input-variant and dialogue
  recoveries do. The subtraction had no explanation, and the retry log line divided the loop's
  attempt index against the retry ceiling (3) rather than the transient retries used against it.
- `runtime/config._integer` and `_number` check `isinstance(raw, bool)` on values read from a
  mapping of strings.
- `relay/connections.Pool.release` starts from `evicted = connection` and clears it only on the
  branch that keeps the connection, so at capacity it closes the connection it was given. The
  result is correct; the shape invites a reader to set the initial value to `None` and leak a
  socket.

## Goals / Non-Goals

**Goals:** a cooling origin refuses a request before the proxy spends work on its body; the
attempt loop and the retry line say what they do; dead and duplicated code in the touched paths is
gone; no behaviour changes beyond the documented admission order.

**Non-Goals:** the three audit observations that rest on accepted requirements — an ordinary
concurrency ceiling, an eight-MiB non-stream bound and the packaged trust store — which each need
their own decision; a status field for resolver occupancy; and any change to retry counts, error
codes, counters or the public grammar.

## Decisions

### D1. The cooldown check moves ahead of the body

`_cooldown_active` takes the handler, the request id and the resolved target instead of the
exchange, and `relay` calls it after the route and method are admitted and before
`_read_responses_body`. The check is keyed by `target.origin`, which `addressing.resolve` produces
from the path alone. Both refusals close the connection, because the body is still unread.

The cost: a request that is both malformed and aimed at a cooling origin now receives the
cooldown refusal. That is the order the capability spec states, and it is the order the client can
act on, because retrying the body cannot succeed while the origin cools down.

Alternatives: keeping the order and shrinking only the read. Rejected: the body is refused or
projected before any refusal is chosen, so a partial read leaves the connection with unread bytes
and the same framing refusal.

### D2. The cooldown cache keeps its expiry-ordered eviction

No change. The sort is what keeps the cache in expiry order, `expires_at` is
`max(existing, now + cooldown)`, and `_purge_expired_locked` scans every key on each call, so the
cache already pays a linear pass and the sort is not its dominant cost. Evicting by recency would
change which keys survive whenever two origins carry different cooldowns — a rate-limit origin can
hold 5 to 300 seconds while an unavailable origin holds 30 — and would not make the bound constant
time, because the purge scan remains.

### D3. One recovery error code

The code is computed once from the one condition that selects it:
`input_capacity_recovery_transport_error` or `input_variant_recovery_transport_error`. `kind` and
`code` both derive from one `capacity` value, and the failure counter, the exhaustion record and
the log event keep their current names.

### D4. Dead request state is deleted

`Exchange.response`, the `accepted` outcome and the branch that reads it are removed. The loop
returns `None` when `_http_error` answers the client; nothing else can follow a terminal outcome.

### D5. The retry budget and its log line name their subjects

The subtraction of `response_failed_stages` keeps its arithmetic and gains one sentence that says
what it excludes and why: compaction stages are subtracted because they spend attempts that are
not transient retries, while a dialogue or input-variant recovery still spends retry budget. The log line reports the transient retries used against the retry
ceiling, `attempt={transient_retries_used + 1}/{retry_ceiling}`, which is the number the decision
it announces compares. Retry counts do not change.

### D6. Three audit observations are withdrawn

`runtime/config._integer` and `_number` keep their `isinstance(raw, bool)` checks:
`tests/runtime/test_configuration.py` requires `ConfigurationError` for a boolean
`PROXY_PORT_ENV` and `WATCHDOG_MAX_BACKOFF_ENV`, and without the checks `int(True)` would read as
`1`. The check is a pinned input-type contract, not dead code.

`relay/connections.Pool.release` keeps its shape. The result is correct, the connection-reuse
tests pin it, and starting from `None` instead of the connection would put a second branch into a
correct function.

### D7. Release metadata stays with the release Change

`VERSION` and `CHANGELOG.md` are not touched here. The release policy orders landing before
release, and a release Change records its publication after the publication exists.

## Risks / Trade-offs

- The admission order changes which refusal a malformed request receives during a cooldown. A test
  forces the body to be absent, so a regression to the old order fails.
- A cooldown refusal now closes the connection instead of leaving it open for reuse. The refusal is
  rare, and a client cannot act on the unread body.
- Deleting `Exchange.response` is a deletion of state that no caller reads; the whole relay test
  set is the evidence.
- The retry line's denominator changes only when a recovery stage consumed an attempt. No counter,
  error code or refusal changes.

### D8. The independent review's findings

The review reported no Critical, three Important and seven Minor findings. Each one is answered
here or in the code that changed.

- **The 429 half was unpinned.** The admission test now runs both refusals, and asserts that
  `admission.read_bounded_body` was never called and that the refusal closes the connection. Both
  parameters fail against the pre-change sources `3720b7ff`, which is the evidence that the test
  pins the new order rather than the old one.
- **A large body and a closing refusal.** Measured on loopback with a 4 MiB body announced and sent
  in full, and with the body announced and withheld: the client read the 503 refusal in both cases
  and the upstream received nothing. The refusal is written before the handler returns, and its
  small payload fits the socket buffer, so no bounded discard and no lingering close is needed.
  The probe lives outside the repository; the two cases that matter are the two parameters above.
- **The retry log line was untested.** `TestTransientRetryBudget` pins `attempt=1/3, 2/3, 3/3`
  across three transient retries, and pins `1/3` as the first retry after a compaction stage. The
  pre-change arithmetic logged `2/3` there, which is the difference the subtraction makes.
- **The route wording.** The check sits on the same admission path for every relayed route, the
  model catalog included; the scenario names a Responses request because only that route carries
  a body whose reading the change moves.
- **The counters.** A cooldown refusal now precedes `record_sanitization`, `responses_received`,
  `large_request` and `request_sanitized`, so those denominators no longer include it. The
  proposal states this.
- **The comment above the subtraction** said recovery stages consume attempts but not retries,
  while only compaction stages are subtracted. It now says what the code does.
- **The new test module** resets telemetry as well as the cooldown, like `InputTransportFixture`.
- **`relay/wire_recovery.py` in the architecture document** (`docs/architecture/authority-and-runtime-boundary.md`)
  names a module that does not exist. That drift predates this change and belongs to a documentation
  change; it is recorded here and left out of this one.
