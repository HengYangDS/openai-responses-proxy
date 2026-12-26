# Design

## Context

The supply report of 2026-12-26T23:23:06Z reads 46 rows with 0 moves due and 6
held. Five held pins equal their admitted releases; one does not:

| Pin      | Now    | Admissible               | Source                              | Ships                  |
| -------- | ------ | ------------------------ | ----------------------------------- | ---------------------- |
| renovate | 45.52.0 | 45.53.0                  | `config.toml [vars] renovate_image` | yes, Renovate runner   |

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

Pending: one independent review of the whole Change before archive.
