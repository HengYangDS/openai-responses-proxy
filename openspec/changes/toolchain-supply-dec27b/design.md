# Design

## Context

The supply report of 2026-12-27T15:34:15Z (conversation record) showed two held
pins behind their admitted releases. The committed reading of
2026-12-27T11:41:46Z before the move records 0 moves and 7 held with
`renovatebot/renovate` 45.53.0 admitted 45.54.4 and `jdx/mise` 2026.12.18
admitted 2026.12.19. The reading written after the moves at
2026-12-27T15:52:46Z records 0 moves and 7 held with current equal to admitted
for all seven held pins, `renovatebot/renovate` 45.54.6 and `jdx/mise`
2026.12.19 among them.

| Pin      | Now        | Admissible | Source                                           | Ships                   |
| -------- | ---------- | ---------- | ------------------------------------------------ | ----------------------- |
| renovate | 45.53.0    | 45.54.6    | `.config/mise/config.toml [vars] renovate_image` | yes, Renovate runner    |
| jdx/mise | 2026.12.18 | 2026.12.19 | `.config/ci/graph/toolchains.cue`                | yes, GitHub Actions job |

## Goals / Non-Goals

**Goals:** move the Renovate image and the Mise CI version to their admitted
releases, leave the reading recorded and the tree's checks green.

**Non-Goals:** the five held pins that equal their admitted releases; removing
the `[hold]` policy entries; a Python or ETHOS move.

## Decisions

### D1. Take exactly the admitted release

The reader is the one statement of the age rule. A release it does not admit
does not enter the tree on a judgement call.

### D2. Version and digest move together; the cue declaration owns the CI version

`vars.renovate_image` in `.config/mise/config.toml` carries the version and the
digest; the digest is read from the ghcr registry manifest of tag 45.54.6.
`miseVersion` in `.config/ci/graph/toolchains.cue` is the single declaration of
the Mise version the GitHub Actions jobs install; the workflow projection and
the test that pins it follow.

### D3. The reading is rewritten after the moves

`mise run supply:write` writes `docs/evidence/supply-reading.json`, which the
offline check reads: an absent, older or foreign reading fails.

### D4. The moves are recorded in the Unreleased changelog

`CHANGELOG.md` records the moves under `## [Unreleased]`; the next release
carries them.

## Risks / Trade-offs

- [a new image digest drifts from the tag] → the reading records the digest row
  and the next refresh reports a move if the tag resolves elsewhere.
- [a Mise patch move changes the CI runner] → the projection check and the full
  proof run on the moved pin; rollback is reverting the declaration.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered with no Important finding and three Minor, each answered:

1. The Context table's source paths lacked their `.config/` prefixes; both rows
   now name the full path.
2. The 15:34:15Z report was cited as the source of the admitted values without
   being stored; the proposal and Context now cite the committed reading of
   15:52:46Z for the admitted values and keep the report only as the trigger.
3. Task 2.1 cites the checks on `307d686d` while the head is `25c09fe9`; the
   later commit changes only that checkbox, so the checks ran on the same code
   and reading.

Checked and correct: all declarations moved and the five mise-action steps
match the five `miseVersion` references; the digest matches ghcr live; the
reading is self-consistent (46 rows, 0 moves, 7 held, current equals admitted
for all seven, digest rows match); the timeline of 45.54.6's age; the tests,
projections, `skip_specs` and the Unreleased bullet.
