# Tasks

## 1. Degraded projection

- [x] 1.1 Add projection tests in `tests/protocol/replay/test_projection.py` for an encrypted agent message with and without routing-header text, root and content-block ciphertext, the default flag unchanged, idempotence, and local rejection of malformed ciphertext (D2). Done when the new degraded-projection tests fail against today's projection and the unchanged-behavior tests pass.
- [x] 1.2 Implement the degraded projection flag through `sanitize_responses_body` and the agent-message projection so the omission marker is emitted whenever ciphertext is removed and the header never stands alone (D2). Done when the projection tests pass.

## 2. HTTP refusal recovery

- [x] 2.1 Add transport tests in `tests/relay/transport/test_recovery.py` for an HTTP 400 `invalid_encrypted_content` refusal: one degraded request with the marker and no ciphertext, same headers, second response relayed, classification and recovery counter counted, a second refusal relayed at two requests, no encrypted content at one request, and a refusal after another recovery path unchanged (D1, D3, D5). Done when the new tests fail against today's relay.
- [x] 2.2 Implement the single degraded attempt in `relay/exchange.py` behind `used_provider_bound_degradation`, re-projecting the current `attempt_body`, and record the recovery counter and log events (D3, D5). Done when the transport tests pass.

## 3. Stream refusal recovery

- [x] 3.1 Add stream tests for a pre-commit `error` or `response.failed` event with `invalid_encrypted_content`: nothing written from the first stream, degraded request sent and second stream relayed; an error after a written event relayed at one request; a degraded stream refused again relayed at two requests; classification and recovery counter counted (D1, D4, D5). Done when the new tests fail against today's stream relay.
- [x] 3.2 Implement the pre-commit refusal hold and the degraded retry in `relay/sse.py` and `relay/downstream.py`, and record the refusal classification on the stream path (D4, D5). Done when the stream tests pass.

## 4. Policy documents

- [x] 4.1 Amend `docs/decisions/dr-0002-provider-portable-stateless-replay.md` with the bounded degraded attempt, its reason and its reversibility, keeping the header-only retry rejected. Done when the document still passes the decision section check.
- [x] 4.2 Update `docs/architecture/authority-and-runtime-boundary.md` for the encrypted `agent_message` paragraph and the `Undecryptable agent content` recovery row. Done when the governance check passes.
- [x] 4.3 Add the changelog entry under Unreleased. Done when the changelog check passes.
