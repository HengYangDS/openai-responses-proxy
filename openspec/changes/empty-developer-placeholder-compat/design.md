# Design

## Context

See `proposal.md` for motivation. The existing projection already omits one valid empty assistant `output_text` placeholder. The reported history has two `developer` messages, each with one valid empty `input_text` block. The original request body was not captured.

## Goals / Non-Goals

**Goals:**

- Omit only one valid empty developer `input_text` placeholder before upstream I/O.
- Preserve real input order, bounded diagnostics, and existing fail-closed behavior.

**Non-Goals:**

- No history rewrite, request replay, installation change, release, or restart.
- No exception for user, system, mixed-content, malformed, or all-empty requests.

## Decisions

**D1 — One predicate names the placeholder of each role.** `is_empty_placeholder` in `content.py` reads one table, the role and the block type that forms its placeholder: `output_text` for assistant, `input_text` for developer. It reuses `is_empty_text_content` for what a valid empty block is. A second predicate beside the assistant's was refused because the two would repeat the same rule. Done when a developer placeholder is omitted, real instructions around it keep their order, and every other empty shape is refused with its own reason.

**D2 — Only the reported shape is admitted.** A rule for several empty blocks, or for system and user messages, was refused: the reported history proves only the single developer block. A request that holds nothing but placeholders is still refused as `empty_portable_input`.

**D3 — Message projection has its own module.** `input.py` held 553 effective lines against the 500 that the repository accepts, so the message and agent projections move to `input_messages.py` unchanged, and `input.py` keeps the sequence. Names used across modules are public, and the shared field check stands beside `reject` in `content.py`. A re-export was refused because the repository requires the defining module.

## Risks / Trade-offs

- [Uncaptured history shape] The original request body was not recorded. Mitigation: accept only the exact single-block shape and keep every other rejection.
- [Provider contract drift] The exception changes a provider-portable input boundary. Mitigation: update the spec and regression tests, then run the repository gates before any installation or release.

## Migration Plan

None. The installed proxy, its service, the client's history and its configuration stay as they are; a later product release carries the fix.
