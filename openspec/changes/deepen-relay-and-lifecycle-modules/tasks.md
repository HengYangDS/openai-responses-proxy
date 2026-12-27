# Tasks

## 1. Relay: stream recovery and recovery session (D2, D3)

- [ ] 1.1 Add `relay/recovery.py` with `RecoverySession` and move the stage and slot limits there (D3).
- [ ] 1.2 Make `Exchange` hold `RecoverySession` and delegate the recovery methods (D3).
- [ ] 1.3 Change `sse.relay(exchange, response)` to the `StreamExchange` protocol and move the degraded-reopen HTTP-error relay into `sse.py` (D2).
- [ ] 1.4 Update relay tests to the new interfaces; `mise run quick` relay tests pass.

## 2. Manifest verifier (D4)

- [ ] 2.1 Add `serving/payload_manifest.py` with `load` and `ManifestError`; map both callers to it (D4).
- [ ] 2.2 Update the serving package file list in `tests/quality/repository/test_product_boundaries.py`; lifecycle and serving tests pass.

## 3. Controller-side handoff request (D5)

- [ ] 3.1 Add `HandoffSettlement` and `request_settled` in `lifecycle/deployment/handoff.py`; make `apply.request_handoff` and `control.reload` branch on it (D5).
- [ ] 3.2 Lifecycle handoff, reload and deployment tests pass.

## 4. Verify

- [ ] 4.1 Run governance, `openspec validate --all --strict` and `mise run quick`.
- [ ] 4.2 Take one independent review of the whole Change and answer its findings (design Review).
