# Design

## Context

A client request enters as raw bytes. `sanitize_responses_body` returns a `ProjectionResult`:
when the request is already portable it hands back the original bytes (`clean`), otherwise it
re-encodes with `ensure_ascii=False` and compact separators. The relay stores that body as the
attempt body. On a structured upstream rejection the recovery module builds one smaller,
request-local projection:

- `recovery/execution.py::compact_request` for an exact capacity rejection, keeping the latest
  turn and declared dependencies;
- `recovery/input.py::build_recovery` for a dialogue recovery on execution failures, keeping the
  current turn.

Both report metrics that the relay logs (`cache_key_removed=...`, dropped items, sizes). Replay
projection owns what portable message, tool-output and ciphertext content is accepted.

## Goals / Non-Goals

- Goal: protocol decisions compare structure (items retained, empty content, ciphertext
  presence), serialize with the repository's UTF-8 policy, and report metrics that can be true.
- Non-goal: changing retry budgets, the recovery selection rules, the sanitizer's own
  serialization policy, or the provider-portable grammar.

## Decisions

### D1 — `compact_request` serialization and cache-key metric (`recovery/execution.py`)

- Serialize candidates with `json.dumps(candidate, ensure_ascii=False, separators=(",", ":"))`
  and treat `TypeError`, `ValueError`, `RecursionError` and `UnicodeError` as "candidate
  declined" (`continue`), matching `build_recovery`.
- Decode `raw` once before the loop and compute `prompt_cache_key_removed` from that original
  object (`isinstance(original, dict) and "prompt_cache_key" in original`). The sanitized
  payload never carries the key because `sanitize_responses_body` removes provider bindings
  before returning.
- Remove `candidate.pop("prompt_cache_key", None)` and `candidate["store"] = False`: both are
  no-ops on an already sanitized payload.

### D2 — One definition of empty text content (`replay/content.py`)

- Add `is_empty_text_content(value: object) -> bool`: true only for a non-empty list whose every
  block is a valid `input_text` or `output_text` block with `text == ""`. Any other shape or an
  invalid block returns false so the regular projection path reports its own rejection.
- `project_input_content` computes `only_empty_text = is_empty_text_content(projected)`.
  Encrypted content with the marker enabled still replaces empty or only-empty-text content
  with the opaque-content marker; otherwise only-empty-text content is rejected as
  `empty_portable_content`, the same reason an empty string or empty list gets.
- `changed` starts at `bool(root_ciphertext)` in `project_input_content`'s list path, and
  `project_assistant_text`'s non-empty string path returns `bool(root_ciphertext)`. A dropped
  root ciphertext is therefore a change on both paths.

### D3 — Tool output emptiness and ciphertext (`replay/input.py::_project_output`)

- `empty_tool_outputs` is true when there is no root ciphertext and the output is `""` or
  `is_empty_text_content(raw_output)`; both forms produce `EMPTY_TOOL_OUTPUT_MARKER` with
  `empty_tool_outputs=1` from this one place.
- A present `encrypted_content` must be a non-empty string; otherwise reject
  `invalid_encrypted_content`. `root_ciphertext` is then `int("encrypted_content" in item)`.

### D4 — Structural gate for dialogue recovery (`recovery/input.py::build_recovery`)

- After the dependency check, decline when `len(dialogue) >= len(input_items)`: a recovery that
  drops no input item is not a recovery, however small the re-serialization is.
- Keep `len(recovery) > budget or len(recovery) >= len(raw)` as the size bound. Declining before
  serialization also avoids calling `dependencies.retain` for a declined recovery.
- Two existing current-turn tests asserted an accepted recovery that dropped no input item; they
  now include a dropped item, and a declined case covers the no-drop boundary.

## Risks / Trade-offs

- A user or developer content list of only empty text blocks is now rejected as
  `empty_portable_content` rather than forwarded as an empty message. A paired tool output with
  that list keeps working through the tool marker.
- `compact_request` now reports `prompt_cache_key_removed=True` when the raw request carried the
  key; its value now matches `build_recovery` for the same request.
- A pretty-printed or escaped client body whose recovery drops no item is declined; the relay
  now moves to its next fallback instead of spending the dialogue recovery on a no-op retry.
- `is_empty_text_content` returns false for malformed blocks, so existing rejection codes for
  those shapes are unchanged.
