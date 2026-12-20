# Design

## Context

A Responses request enters `relay/responses.py::relay`, which resolves the upstream target
(`addressing.py`), admits the body, sanitizes it and builds an `Exchange`
(`relay/exchange.py`). The exchange opens upstream attempts through `relay/upstream.py`, whose
`_DeadlineConnection` and `_DeadlineReader` spend one exchange deadline across DNS, connect,
TLS, headers and body reads, and whose `_Resolver` runs native `getaddrinfo` on four daemon
threads. Streams are relayed by `relay/sse.py::_read_one_stream`; the model catalog is relayed
by `relay/downstream.py::relay_readonly_body`. Runtime status is composed in
`serving/entrypoint.py::runtime_status` from `relay/telemetry.py::status`, admission and the
handoff identity. Logs pass through `relay/operational_log.py` into
`runtime/bounded_log.py`, and portable roots come from `runtime/config.py`.

## Goals / Non-Goals

- Goal: deadline enforcement, failure classification, diagnostics and path resolution depend on
  structure that is checked and observable, not on incidental byte spelling, private attribute
  layout or silent fallbacks.
- Non-goal: changing retry ceilings, recovery selection, the SSE event grammar, the wire
  protocol, the cooldown algorithm's eviction order, or the lifecycle and publication paths.

## Decisions

### D1 — Read-timeout arming fails loudly (`relay/upstream.py`)

- `set_read_timeout` keeps its native attribute paths, but when no candidate exposes
  `settimeout` it raises `ReadTimeoutUnavailableError` instead of returning silently. The error
  reaches the existing bounded handlers: an SSE read becomes `read_error` (D9), a catalog body
  failure logs its exception label, and a JSON terminal body is rejected as
  `invalid_responses_success_body` with the label.
- The deadline test also drives a response produced by `deadline_opener` against a loopback
  server whose body stalls, so a changed CPython attribute layout fails the test rather than
  passing through a hand-built stand-in.

### D2 — Resolver state in runtime status (`relay/upstream.py`, `relay/telemetry.py`, `serving/entrypoint.py`)

- `_Resolver` counts lookups it resolved and failed and exposes `snapshot()` with
  `threads_started`, `thread_limit`, `pending`, `resolved` and `failed`. A lookup outliving its
  waiters stays counted as pending until its thread finishes.
- `upstream.resolver_status()` returns that snapshot; `telemetry.status` takes a `resolver`
  mapping and adds it under `"resolver"`; `entrypoint.runtime_status` passes
  `upstream.resolver_status()`.
- Done-when: `/healthz` reports the resolver state, including a pending lookup while
  `getaddrinfo` is blocked.

### D3 — Cooldown eviction orders keys only over capacity (`relay/cooldown.py`)

- `remember_failure` purges expired entries, stores the later deadline, and sorts and evicts
  only when the cache holds more than `max(1, capacity)` keys. The eviction contract (the
  soonest-expiring keys leave) is unchanged.

### D4 — Blocked classification reads the structured error (`relay/telemetry.py`)

- For a 400 body the decoded `error` object decides the class: `error.get("code") ==
  "invalid_prompt"` and a string `message` starting with `Request blocked.` — the same
  structured condition `retry_disposition` returns `"full"` for. The raw byte match on
  `"code":"invalid_prompt"` and `request blocked` is removed.

### D5 — Route port digits are bounded before parsing (`relay/addressing.py`)

- `_canonical_authority` strips leading zeros from the port digits, refuses a significant
  digit string longer than `str(_PORT_MAX)`, and only then calls `int()`. A 5000-digit port
  resolves to `None` and the request is refused locally as `upstream_route_invalid`.

### D6 — Catalog deadline before commitment and truncation logging (`relay/downstream.py`, `relay/responses.py`)

- `relay_readonly_body` tracks whether headers were committed. An `ExchangeDeadlineError`
  before commitment is answered through a `deadline_failure` callback that sends the 504
  `catalog_deadline_exceeded` payload with the existing finite failure-write budget; after
  commitment it closes the connection and logs the exception label as before.
- The three truncation returns (byte overflow, incomplete read, declared length unmet at EOF)
  call `log_failure` with a bounded reason (`reason=overflow`, `reason=incomplete_read`,
  `reason=length_mismatch`) before closing the connection; the exception path keeps
  `exception=<Label>`. `_relay_catalog`'s `log_body_failure` writes the received detail.

### D7 — Admission-failure telemetry precedes the client write (`relay/responses.py`)

- On the framing-rejection path the counter, failure class and log line are recorded before
  `send_payload`, so a client close during the write cannot drop them. `_refuse_route` already
  records its failure before writing and keeps its line after the write.

### D8 — Exchange recovery accounting (`relay/exchange.py`, `protocol/recovery/execution.py`)

- Remove the unreachable `"once"` disposition: `retry_disposition` returns `""` for a 400
  `invalid_payload`, and `_http_error` drops the `"once"` ceiling and delay branches. A 400
  that matches no request-changing recovery relays terminal after one attempt.
- `_transport_error` compares the stage-adjusted count `attempt - exchange.response_failed_stages`
  with `_MAX_ATTEMPTS - 1`, mirroring `_http_error`; the retry line names
  `attempt=<used+1>/<ceiling>`. Both retry paths index `_BACKOFFS` by that same stage-adjusted
  count.
- `accepted_recovery` returns without recording when `used_input_variant_dialogue` is set: the
  input-variant acceptance is recorded once by `input_variant_accepted` when the client
  receives the response, so a compaction stage that ran earlier is not credited as accepted.

### D9 — SSE tail, read failure and dead fallback (`relay/sse.py`)

- `_read_one_stream` marks a clean end only when `read_chunk` returns `b""` with no failure.
  A buffered tail is processed only at a clean end, with `b"\n\n"` appended so the client
  receives a terminated event. A timeout, a generic read failure or an incomplete read leaves
  the tail unprocessed.
- A generic read failure sets `upstream_detail = "read_error"`; timeout and deadline keep their
  names.
- `why = terminal` replaces `terminal or result["detail"]`, which could never fall back because
  the reconnect path only continues for `terminal == "response.failed"`.

### D10 — Log redaction, file opening and dead path fallback (`runtime/bounded_log.py`, `relay/operational_log.py`)

- The credential pattern accepts an optional closing quote after the key, an optional opening
  quote before the value, an optional `Basic` or `Bearer` scheme word, and a value quoted with
  matching `"..."` or `'...'` containing spaces or the other quote kind, in addition to the
  existing unquoted forms.
- `append` opens the log with `os.open(path, O_WRONLY | O_CREAT | O_APPEND | O_NOFOLLOW, 0o600)`
  (using `getattr(os, "O_NOFOLLOW", 0)` where the platform lacks it, as `owned_files` does),
  tightens the opened descriptor with `os.fchmod(fd, 0o600)`, and wraps it with `os.fdopen`.
  `rotate` keeps its regular-file check.
- `safe_request_path` drops the unreachable `or "/"`.

### D11 — Portable roots accept only absolute overrides (`runtime/config.py`)

- `XDG_DATA_HOME` and `XDG_STATE_HOME` are used only when non-empty and absolute; otherwise the
  default under the user's home applies. `PROXY_LOG` and `WATCHDOG_LOG` overrides are used only
  when non-empty and absolute; otherwise the default under the state root applies.

### D12 — Test fixture startup cleanup (`tests/relay/fixtures.py`)

- `serve_proxy` wraps proxy creation and thread start so any failure shuts down the upstream
  server and thread, restores `operational_log.LOG_PATH` and `_UPSTREAM_PORT`, and re-raises.

## Risks / Trade-offs

- A response whose socket layout cannot be reached now fails the exchange with
  `ReadTimeoutUnavailableError` instead of reading without a timeout; on CPython 3.14 the
  native paths are covered by a real loopback deadline test.
- Removing `"once"` changes a 400 `invalid_payload` from an intended single retry (never
  executed) to a terminal relay; no request-changing recovery exists for that code.
- A relative `PROXY_LOG` or `WATCHDOG_LOG` value now falls back to the state-root default
  instead of being used as a working-directory path.
- The redaction pattern can consume a quoted value that contains spaces; a quoted value is
  redacted whole rather than partially.
- A tail discarded on a non-clean end was previously forwarded as a possibly truncated event;
  the client now sees the stream ending without that event and the stream is named by its
  failure detail.

## Review outcome

An independent reviewer, given the change commit and a separate checkout, requested changes:
the D8 regression test asserted log and counter names that do not exist, so it could not catch
a regression; both retry paths still indexed `_BACKOFFS` by the raw attempt; an
`IncompleteRead` partial tail was processed on the following clean EOF; the redaction pattern
stopped at the other quote kind inside a quoted value; and the resolver `resolved`/`failed`
counters and the relay-level 400 `invalid_payload` single attempt had no focused test. All are
answered in code and tests: the test asserts the real names
(`event=response_failed_compact_recovery_accepted`, `response_failed_compaction_accepted`),
both retry paths index the backoff by the stage-adjusted count, a tail is processed only when
`upstream_detail == "eof"`, the quoted value branches match their own quote kind, and the two
missing tests were added. The reviewer re-checked the fix commit, confirmed all five findings
resolved with no new issue, and reported the relay, runtime, protocol and serving suites
passing.
