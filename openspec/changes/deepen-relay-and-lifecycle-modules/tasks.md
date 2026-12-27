# Tasks

## 1. Relay: stream recovery and recovery session (D2, D3)

- [x] 1.1 Add `relay/recovery.py` with `RecoverySession` and move the stage and slot limits there (D3) — `e6cbbd28`.
- [x] 1.2 Make `Exchange` hold `RecoverySession` and delegate the recovery methods (D3) — `e6cbbd28`, `a5f0f280`.
- [x] 1.3 Change `sse.relay(exchange, response)` to the `StreamExchange` protocol and move the degraded-reopen HTTP-error relay into the exchange (D2) — `e6cbbd28`, `a5f0f280`.
- [x] 1.4 Update relay tests to the new interfaces; `mise run quick` relay tests pass — `e6cbbd28`, `a5f0f280`; relay suite 508 passed and SSE suite 136 passed before the full `quick` run.

## 2. Manifest verifier (D4)

- [x] 2.1 Add `serving/payload_manifest.py` with `load` and `ManifestError`; map both callers to it (D4) — `e6cbbd28`.
- [x] 2.2 Update the serving package file list in `tests/quality/repository/test_product_boundaries.py`; lifecycle and serving tests pass — `e6cbbd28`; manifest tests 75 passed.

## 3. Controller-side handoff request (D5)

- [x] 3.1 Add `HandoffSettlement` and `request_settled` in `lifecycle/deployment/handoff_request.py`; make `apply.request_handoff` and `control.reload` branch on it (D5) — `e6cbbd28`, `71c13a0f`.
- [x] 3.2 Lifecycle handoff, reload and deployment tests pass — `e6cbbd28`; 67 passed, 7 subtests passed.

## 4. Verify

- [x] 4.1 Run governance, `openspec validate --all --strict` and `mise run quick` — `quick` 660 passed / 26 deselected / 7 subtests on `71c13a0f`; OpenSpec 10 passed; governance and quality rc=0 on `8d3d71da`.
- [ ] 4.2 Take one independent review of the whole Change and answer its findings (design Review).
