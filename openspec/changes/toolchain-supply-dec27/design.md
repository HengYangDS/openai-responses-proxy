# Design

## Context

The supply report of 2026-12-26T23:23:06Z (conversation record) read 46 rows
with 0 moves due and 6 held. Five held pins equalled their admitted releases;
one did not. The committed reading of 2026-12-26T23:31:25Z after the move
records 0 moves and 6 held with current equal to admitted for all six.

| Pin      | Now     | Admissible | Source                              | Ships                |
| -------- | ------- | ---------- | ----------------------------------- | -------------------- |
| renovate | 45.52.0 | 45.53.0    | `config.toml [vars] renovate_image` | yes, Renovate runner |

## Goals / Non-Goals

**Goals:** move the Renovate image to its admitted release with its digest,
leave the reading recorded and the tree's checks green.

**Non-Goals:** the five held pins that equal their admitted releases; removing
the `[hold]` policy entries; a Python or ETHOS move.

## Decisions

### D1. Take exactly the admitted release

The reader is the one statement of the age rule. A release it does not admit
does not enter the tree on a judgement call.

### D2. Version and digest move together

`vars.renovate_image` in `.config/mise/config.toml` carries the version and the
digest; the digest is read from the ghcr registry manifest of tag 45.53.0.

### D3. The reading is rewritten after the move

`mise run supply:write` writes `docs/evidence/supply-reading.json`, which the
offline check reads: an absent, older or foreign reading fails.

### D4. The move is recorded in the Unreleased changelog

`CHANGELOG.md` records the move under `## [Unreleased]`; the next release
carries it.

## Risks / Trade-offs

- [a new image digest drifts from the tag] → the reading records the digest row
  and the next refresh reports a move if the tag resolves elsewhere.
- [a patch move changes Renovate's policy validation] → `mise run quick` runs
  on the moved pin before archive; rollback is reverting the declaration.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered with no Important finding and four Minor, each answered:

1. The comment in `tests/forge/test_dependency_proposals.py` still cited
   Renovate's schema 45.52.0; it now says 45.53.0.
2. The Context cited only the pre-move report of 23:23:06Z, which is not in the
   tree; it now names that report as the conversation record and adds the
   committed reading of 2026-12-26T23:31:25Z.
3. Task 1.2's completion condition named the report while its evidence was the
   reading; it now states the reading's condition.
4. The Unreleased changelog carried two Renovate bullets; it now reads as one
   net move (45.53.0) in the toolchain bullet.

Checked and correct: the version and digest in `config.toml`, the reading's
counts and digest row, the age arithmetic (45.53.0 published 2026-12-25T13:53Z,
past 24h + 30m; 45.55.0 not admitted), `skip_specs`, the design sections and the
task statuses.
