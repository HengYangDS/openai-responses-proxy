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

Split the existing oversized replay input module at the message/agent adapter boundary into `input_messages.py` and the remaining sequence owner. Add an `empty_developer_placeholder` predicate in the message adapter beside the assistant predicate. The message projector omits only a matching `developer` item. The existing content validator continues to reject extra fields, invalid blocks, mixed content, user or system empty content, and a request that becomes empty after omission. A broader rule for multiple empty blocks was rejected because the captured evidence proves only the single-block shape. A re-export compatibility module was rejected because this repository requires concrete defining modules and the only callers are repository-owned.

## Risks / Trade-offs

- [Uncaptured history shape] The original request body was not recorded. Mitigation: accept only the exact single-block shape and keep every other rejection.
- [Provider contract drift] The exception changes a provider-portable input boundary. Mitigation: update the spec and regression tests, then run the repository gates before any installation or release.

## Migration Plan

Validate in this independent worktree only. Leave the current installed 8.0.12 proxy, loopback service, client history, and configuration unchanged. Revert the worktree files to the recorded preimage to roll back the local experiment.
