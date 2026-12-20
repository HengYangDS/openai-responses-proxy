# Proposal

## Why

Six spots in the protocol layer let byte length or a post-sanitization view stand in for the
structure of the client's request (plan 2026-12-17, P4; root cause R3):

- `recovery/execution.py::compact_request` serializes with `json.dumps`'s default
  `ensure_ascii=True`, so a CJK or emoji body is measured as `\uXXXX` escapes (6–12 bytes per
  character instead of 2–4) and compaction can miss the budget or be declined although items
  were removed. Its `json.dumps` call is also unguarded, so a serialization failure would
  propagate out of the recovery path instead of declining recovery.
- The same function computes `prompt_cache_key_removed` against the sanitized payload, where
  `sanitize_responses_body` has already stripped `prompt_cache_key`, so the reported metric is
  always `False`.
- `replay/content.py::project_input_content` accepts content that consists only of empty text
  blocks (`[{"type":"input_text","text":""}]`) although `""` is rejected as
  `empty_text_content`. The `changed` flag also disagrees with `root_ciphertext` between the
  string and list paths of `project_input_content` and `project_assistant_text`.
- `replay/input.py::_project_output` accepts an empty `encrypted_content` string and counts it
  as root ciphertext, so `{"output":"","encrypted_content":""}` is reported as an omitted opaque
  block although there was no ciphertext.
- `recovery/input.py::build_recovery` gates a recovery on `len(recovery) < len(raw)`, so a
  whitespace-pretty or `\uXXXX`-escaped client body whose recovery dropped no input item is
  returned as a recovery with `dropped_input_items=0`; the relay then retries the same input
  once and reports the dialogue recovery exhausted, costing an upstream round trip and the
  one-shot recovery.

## What Changes

- `compact_request` serializes with `ensure_ascii=False`, declines a candidate whose
  serialization raises `TypeError`, `ValueError`, `RecursionError` or `UnicodeError`, and reports
  `prompt_cache_key_removed` from whether the original request carried the key: the projection
  records it before sanitization, the relay passes it to every recovery call, and direct callers
  without that value fall back to the decoded raw request.
- Empty text content has one definition (`is_empty_text_content` in `replay/content.py`):
  `project_input_content` rejects only-empty-text content as `empty_portable_content` unless an
  encrypted-content marker replaces it, and `_project_output` maps the list form to the same
  empty-result marker as `""`. The `changed` flag starts from `bool(root_ciphertext)` on both
  content paths.
- `_project_output` rejects an empty `encrypted_content` string as `invalid_encrypted_content`.
- `build_recovery` declines a recovery that drops no input item before the byte-length check.

Not breaking: the CLI surface, wire protocol, storage layout and loopback boundary are unchanged;
no dependency is added.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `provider-portable-responses`: the paired empty tool result requirement also covers an output
  that is a list of only empty text blocks, which maps to the same empty-result marker as `""`.
  The empty-dialogue, fail-closed replay and smaller-request recovery requirements already state
  the behavior the other fixes restore.

## Impact

- `src/openai_responses_proxy/protocol/recovery/execution.py`
- `src/openai_responses_proxy/protocol/recovery/input.py`
- `src/openai_responses_proxy/protocol/replay/content.py`
- `src/openai_responses_proxy/protocol/replay/input.py`
- `src/openai_responses_proxy/protocol/replay/projection.py`
- `src/openai_responses_proxy/relay/responses.py`
- `src/openai_responses_proxy/relay/exchange.py`
- Tests: `tests/protocol/replay/test_content.py`, `tests/protocol/replay/test_tool_projection.py`,
  `tests/protocol/replay/test_projection.py`, `tests/protocol/recovery/test_execution.py`,
  `tests/protocol/recovery/test_input.py`, `tests/relay/test_input_recovery.py`,
  `tests/relay/transport/test_recovery.py`.
- Acceptance: protocol and relay suites, then the Change's full proof and hosted CI. This Change
  states no release, installation or runtime-acceptance claim.
