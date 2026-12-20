# Proposal

## Why

Twelve spots in the relay and its runtime support let incidental byte shapes, private attribute
layouts and silent fallbacks decide whether a deadline is enforced, how a failure is named, and
whether a diagnostic survives the client's connection (plan 2026-12-17, P5; root causes W2 and
E5):

- `relay/upstream.py::set_read_timeout` walks six private CPython attribute paths and silently
  returns when none matches, so a stalled upstream read can outlive the exchange deadline with no
  signal. The resolver behind `resolve` runs on daemon threads and is invisible in runtime
  status, so a stuck lookup cannot be observed.
- `relay/cooldown.py::remember_failure` sorts up to 1024 keys on every failure.
- `relay/telemetry.py::classify_upstream_failure` matches the raw byte string
  `"code":"invalid_prompt"` plus `request blocked`, so an upstream error body written with any
  whitespace is classified `response_failed` instead of `blocked_invalid_prompt`.
- `relay/addressing.py::_canonical_authority` calls `int()` on an unbounded port digit string,
  so a port longer than the interpreter's digit limit raises `ValueError` out of route
  resolution.
- `relay/downstream.py::relay_readonly_body` catches every exception and closes the connection,
  so a catalog deadline that expires before the headers are sent gives the client a closed
  connection instead of the 504; its overflow, incomplete-read and length-mismatch paths return
  without calling `log_failure`.
- `relay/responses.py::relay` records the framing-rejection counter, failure class and log line
  after writing the response, so a client that closes before the write loses them.
- `relay/exchange.py` carries an unreachable `"once"` disposition (returned only for a 400
  `invalid_payload`, which the retry predicate excludes), counts transport retries on the raw
  attempt index instead of the stage-adjusted count the HTTP path uses, and records an
  input-variant acceptance as compaction acceptance when a compaction stage ran earlier.
- `relay/sse.py::_read_one_stream` processes an unterminated buffered tail as an event on
  timeout or read failure, forwards a tail at clean EOF without its terminator, leaves a generic
  read failure named `eof`, and keeps a dead `why` fallback.
- `relay/operational_log.py::safe_request_path` keeps an unreachable `or "/"`.
- `runtime/bounded_log.py` redaction leaks `Authorization: Basic <token>` and quoted keys such
  as `"api_key": "secret"`, and the log file is opened with umask permissions then `chmod`,
  following a symbolic link swapped in between `lstat` and open.
- `runtime/config.py` lets an empty or relative `XDG_DATA_HOME`/`XDG_STATE_HOME` and a relative
  `PROXY_LOG`/`WATCHDOG_LOG` value produce a working-directory-relative root or log path.
- `tests/relay/fixtures.py::serve_proxy` leaks the upstream server when proxy startup fails.

## What Changes

- `set_read_timeout` raises `ReadTimeoutUnavailableError` when no response socket exposes
  `settimeout`; a deadline test drives a real native response so a changed CPython layout fails
  the test instead of passing silently.
- Runtime status (`/healthz`) reports the resolver state: threads started, thread limit, pending
  lookups, and resolved and failed lookups.
- Cooldown eviction orders keys only when the cache exceeds its capacity.
- Blocked classification decodes the 400 error object and requires `code == "invalid_prompt"`
  with a `Request blocked.` message, the same contract `retry_disposition` uses.
- Port digits are bounded after stripping leading zeros before `int()`.
- `relay_readonly_body` answers a pre-header `ExchangeDeadlineError` with the catalog 504
  failure, and logs each truncation path with a bounded reason.
- The framing-rejection counter, failure class and log line are recorded before the client
  write.
- The `"once"` disposition is removed: a 400 `invalid_payload` relays terminal like any other
  unmatched 400. Transport retries compare the stage-adjusted attempt count, and an
  input-variant acceptance is never recorded as compaction acceptance.
- SSE processes a buffered tail only at clean EOF and forwards it with its terminator; a
  generic read failure is named `read_error`; the dead `why` fallback is removed.
- The unreachable `or "/"` is removed.
- Redaction covers scheme-prefixed credentials and quoted keys and values; the log file is
  opened with `O_NOFOLLOW` and mode 0600 through `os.open` and tightened with `fchmod`.
- Empty or relative XDG and log path overrides fall back to the defaults under the user's home.
- `serve_proxy` releases its upstream server and restores module state on startup failure.

Not breaking: the CLI surface, wire protocol, storage layout and loopback boundary are unchanged;
no dependency is added.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `provider-portable-responses`: runtime status reports the upstream resolver state; blocked
  classification reads the structured error object; a 400 that matches no recovery relays after
  one attempt; recovery telemetry names the strategy the upstream accepted; an unterminated SSE
  tail is forwarded only at a clean end and a generic read failure is named `read_error`; a
  catalog deadline before commitment answers the deadline failure and truncation is logged; log
  redaction and log file opening resist credential and link shapes; route port digits are
  bounded before parsing.
- `product-interface`: portable data and state roots and log paths treat empty or relative
  overrides as unset.

## Impact

- `src/openai_responses_proxy/relay/upstream.py`
- `src/openai_responses_proxy/relay/cooldown.py`
- `src/openai_responses_proxy/relay/telemetry.py`
- `src/openai_responses_proxy/relay/addressing.py`
- `src/openai_responses_proxy/relay/downstream.py`
- `src/openai_responses_proxy/relay/responses.py`
- `src/openai_responses_proxy/relay/exchange.py`
- `src/openai_responses_proxy/protocol/recovery/execution.py`
- `src/openai_responses_proxy/relay/sse.py`
- `src/openai_responses_proxy/relay/operational_log.py`
- `src/openai_responses_proxy/runtime/bounded_log.py`
- `src/openai_responses_proxy/runtime/config.py`
- `src/openai_responses_proxy/serving/entrypoint.py`
- Tests: `tests/relay/test_transport_deadline.py`, `tests/relay/test_cooldown.py`,
  `tests/relay/test_response_endings.py`, `tests/relay/test_rate_limit_transport.py`,
  `tests/relay/test_catalog_deadline.py`, `tests/relay/test_transport_failures.py`,
  `tests/relay/sse/test_framing.py`, `tests/relay/transport/test_recovery.py`,
  `tests/relay/transport/test_admission.py`, `tests/relay/test_input_recovery.py`,
  `tests/protocol/recovery/test_execution.py`, `tests/runtime/test_bounded_log.py`,
  `tests/runtime/test_configuration.py`, `tests/relay/fixtures.py`.
- Acceptance: relay, protocol, runtime and serving suites, then the Change's full proof and
  hosted CI. This Change states no release, installation or runtime-acceptance claim.
