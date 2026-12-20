# Tasks

## 1. Protocol correctness

- [ ] 1.1 Write failing tests for: a CJK/emoji body at the capacity budget boundary in `compact_request`; `prompt_cache_key_removed` derived from the raw request; `[{"type":"input_text","text":""}]` rejected in a user message and mapped to the empty tool marker as a paired tool output; the `changed` flag with root ciphertext on both content paths; `{"output":"","encrypted_content":""}` rejected as `invalid_encrypted_content`; a whitespace-pretty body whose dialogue recovery drops nothing declined by `build_recovery` and by the relay without an upstream round trip. Update the `provider-portable-responses` delta where the scenario wording changes. Done when the new tests fail for the documented reason and the rest of the protocol suites pass.
- [ ] 1.2 Implement D1–D4 in `recovery/execution.py`, `recovery/input.py`, `replay/content.py`, `replay/input.py`. Done when the protocol, replay and relay suites pass.
- [ ] 1.3 Run `mise run quick` and the formatting and type checks. Done when all pass.
- [ ] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
