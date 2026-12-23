# Tasks

## 1. Accept the placeholder

- [x] 1.1 Omit a developer message of exactly one valid empty `input_text` block (D1, D2). Done when tests show the placeholder omitted, real instructions kept in order, and every other empty developer shape refused.
- [x] 1.2 State the behavior in the `provider-portable-responses` delta and `CHANGELOG.md`. Done when `openspec validate --all --strict` passes.

## 2. Verify

- [x] 2.1 Run governance, ruff, `openspec validate --all --strict` and the protocol and relay tests on the final planning head. Done when each exits 0 and the paradigm reports no gap. On `6dfdd87f`: each exits 0, OpenSpec reports 10 passed, 474 tests and 126 subtests pass over the protocol, relay recovery and repository tests, and the paradigm reports no gap.
- [x] 2.2 Read one independent review of the whole Change by a fresh session and answer it. Done when every finding is answered in code or in `design.md`. The reviewer read `814bd8fd..be63c7b2`, approved the code and found 1 Important (the size given as the reason for a module split was wrong) and 2 Minor (a moved function described as unchanged; a missing scenario and metric assertion); `6dfdd87f` drops the split and answers all three.

The full proof, the archive and the landing are lifecycle steps this file does not record as tasks (CONTRIBUTING, "A source-only Change closes in one order").
