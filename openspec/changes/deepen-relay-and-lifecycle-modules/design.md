# Design

## Context

The review of 2026-12-27 named four deepening candidates, all approved for
implementation. Each moves behavior to the module that owns the concept and
shrinks the interface callers must learn. Behavior, wire output, log lines
and user-visible messages stay unchanged.

## Goals / Non-Goals

**Goals:** one owner per concept in the four seams; fewer parameters and
callbacks at each interface; tests cross the same interface as callers.

**Non-Goals:** any change to relay, recovery, manifest or handoff behavior;
new capabilities or spec deltas; a glossary or decision record beyond this
Change.

## Decisions

### D1. One Change for all four deepenings

The four candidates touch disjoint seams except candidates 1 and 4, which
share `relay/exchange.py` and `relay/sse.py`. One Change keeps the relay
seam coherent and lets one proof cover it.

### D2. `sse.relay` takes the exchange, not five callbacks

`sse.relay(exchange, response)` accepts a `StreamExchange` protocol defined
in `relay/sse.py`: `handler`, `request_id`, `deadline`,
`used_input_variant_dialogue`, `upstream`, `prepare_provider_bound_degradation`,
`apply_provider_bound_degradation`, `input_variant_accepted`,
`provider_bound_accepted`, `send_stream_headers` and `log`. The degraded-reopen
HTTP-error relay moves into `sse.py` as a private function. The real
`Exchange` gains `send_stream_headers(response)`. `downstream.relay_sse`
keeps its signature and the post-result decisions.

### D3. Recovery attempt state lives in `RecoverySession`

`relay/recovery.py` defines `RecoverySession` holding the attempt body,
input dependencies, prompt-cache-key flag, stage counter, metrics, used flags
and the prepared provider-bound body. Its methods own the bounded recovery
decisions and accepted/exhausted records; each takes the exchange's `log`
callable. The stage and slot limits move to `recovery.py`. `Exchange` holds
`recovery: RecoverySession` and keeps thin delegating methods for the
downstream protocol.

### D4. One payload manifest verifier in `serving/payload_manifest.py`

`load(root, *, require_receipt_file)` parses and verifies a manifest and
raises `ManifestError(kind, detail)` for the first failure; `kind` is a closed
set of literals. `lifecycle.projection.verify_payload_manifest` maps each kind
to its existing message and `(False, message)`; `serving.identity` maps each
kind to its existing `ValueError` message. File digests are checked against
`root`; the serving set must equal the file set, satisfy
`REQUIRED_RUNTIME_FILES` and `is_runtime_file`, and match the aggregate.

### D5. One controller-side handoff request in `handoff.request_settled`

`handoff.request_settled(ctx, expected, *, source_listener, source_runtime,
runtime_reader, timeout_seconds)` performs `request` and, on any failure,
`resolve_after_controller_failure`, catching `OSError` and `RuntimeError` as
unknown. It returns `HandoffSettlement(acknowledged, recovered_runtime,
failure, unresolved)`. `apply.request_handoff` and `control.reload` branch on
the settlement and raise their own errors and messages.

## Risks / Trade-offs

- [test call sites change] → the existing 660-test suite runs on every step;
  tests only switch construction to the new interface, assertions stay.
- [message drift between the two manifest verifiers] → projection's success
  and failure strings and identity's `ValueError` strings stay as they are,
  mapped by kind.
- [a widened resolver catch in apply] → the resolver now treats any
  `RuntimeError` as unknown; the resolver raises only `OSError` and
  `InstallError`, and `InstallError` is a `RuntimeError`.

## Review

Pending.
