# Tasks

## 1. Relay robustness and observability

- [x] 1.1 Write failing tests for: `set_read_timeout` raising on an unknown layout and a real loopback deadline read; `/healthz` resolver state with a pending lookup; cooldown ordering only over capacity; a spaced blocked 400 classified `blocked_invalid_prompt`; a 5000-digit port refused locally; a pre-header catalog deadline answered 504 and each truncation reason logged; framing-rejection telemetry recorded before the client write; a 400 `invalid_payload` relayed once; the transport retry budget after a compaction stage; an input-variant acceptance after a compaction stage; a clean-EOF tail forwarded with its terminator while a timeout or read error discards it; `read_error` detail; redaction of `Basic` and quoted keys; a symbolic-link log path not followed; relative or empty XDG and log overrides; `serve_proxy` startup-failure cleanup. Update existing expectations where these contracts change. Done when the new tests fail for the documented reason and the unaffected relay, protocol and runtime suites pass.
- [x] 1.2 Implement D1–D12 in `relay/upstream.py`, `relay/cooldown.py`, `relay/telemetry.py`, `relay/addressing.py`, `relay/downstream.py`, `relay/responses.py`, `relay/exchange.py`, `protocol/recovery/execution.py`, `relay/sse.py`, `relay/operational_log.py`, `runtime/bounded_log.py`, `runtime/config.py`, `serving/entrypoint.py` and `tests/relay/fixtures.py`. Done when the relay, protocol, runtime and serving suites pass.
- [x] 1.3 Run `mise run quick` and the formatting and type checks. Done when all pass.
- [x] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
