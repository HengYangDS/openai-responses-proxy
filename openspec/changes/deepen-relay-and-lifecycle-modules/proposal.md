# Proposal

## Why

The architecture review of 2026-12-27 (conversation record, four candidates)
found four shallow seams where one concept is spread across callers and
callbacks:

1. `sse.relay` takes ten parameters, five of them callbacks that
   `downstream.relay_sse` builds from the exchange, so the stream-recovery
   decision lives in an adapter instead of in the exchange.
2. `lifecycle.projection.verify_payload_manifest` and `serving.identity`
   each validate the same payload manifest independently, with two sets of
   rules and two sets of messages.
3. `deployment.apply.request_handoff` and `control.reload` each repeat the
   controller-side handoff request, the resolve-after-failure call and the
   three-way outcome branch.
4. `relay.exchange.Exchange` carries thirteen recovery fields and the
   module-level recovery functions mutate them from outside, so no object
   owns the recovery attempt state.

## What Changes

- `relay/sse.py` and `relay/downstream.py`: `sse.relay(exchange, response)`
  takes the exchange through a `StreamExchange` protocol instead of the five
  callbacks; the exchange owns reopen, provider-bound degradation, accepted
  recording and the degraded-reopen HTTP-error relay.
- `relay/recovery.py` (new): `RecoverySession` owns the attempt body,
  dependencies, stage counters, metrics and used flags, and the bounded
  recovery decisions; `Exchange` holds one and delegates to it.
- `serving/payload_manifest.py` (new): one manifest parser and verifier,
  `load(root, require_receipt_file=...)`, raising `ManifestError(kind,
detail)`; `lifecycle.projection.verify_payload_manifest` and
  `serving.identity` map its kinds to their own messages.
- `lifecycle/deployment/handoff_request.py`: `request_settled(...)` returns a
  `HandoffSettlement` (acknowledged result, recovered runtime, failure,
  unresolved) for both controller callers; `apply.request_handoff` and
  `control.reload` branch on the settlement only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and the Change sets `skip_specs`.

## Impact

No payload shape, wire behavior, error text or client-facing behavior
changes. Tests that build `Exchange` or call `sse.relay` directly are
updated to the new interfaces.
