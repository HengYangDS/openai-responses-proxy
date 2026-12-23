# Tasks

## 1. Accept the placeholder

- [x] 1.1 Omit a developer message of exactly one valid empty `input_text` block (D1, D2). Done when tests show the placeholder omitted, real instructions kept in order, and every other empty developer shape refused.
- [x] 1.2 Move the message and agent projections to `input_messages.py` (D3). Done when both modules are within the code-size limit and the moved functions are unchanged.
- [x] 1.3 State the behavior in the `provider-portable-responses` delta and `CHANGELOG.md`. Done when `openspec validate --all --strict` passes.

## 2. Verify

- [ ] 2.1 Run governance, ruff, `openspec validate --all --strict` and the protocol and relay tests on the final planning head. Done when each exits 0 and the paradigm reports no gap.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session and answer it. Done when every finding is answered in code or in `design.md`.

The full proof, the archive and the landing are lifecycle steps this file does not record as tasks (CONTRIBUTING, "A source-only Change closes in one order").
