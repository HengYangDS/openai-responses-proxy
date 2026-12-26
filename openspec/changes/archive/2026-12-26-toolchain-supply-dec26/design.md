# Design

## Context

The supply reader reads every declared pin from the file that owns it and holds
the six host-managed pins whose admitted releases move only with a toolchain
Change. The committed reading of 2026-12-26T05:55:03Z and the pre-move
conversation read of 2026-12-26T08:56:48Z report 0 moves due and 6 held across
46 rows.

| Pin             | Now       | Admissible                | Source                                | Ships                         |
| --------------- | --------- | ------------------------- | ------------------------------------- | ----------------------------- |
| node            | 26.15.0   | 26.15.1 (12-17T00:00Z)    | `.config/mise/config.toml [tools]`    | yes, local toolchain and CI   |
| uv              | 0.13.15   | 0.14.0 (12-17T22:56Z)     | `config.toml`, `.config/mise/uv.toml` | yes, local toolchain and CI   |
| cue             | 0.18.0    | 0.18.1 (12-16T14:12Z)     | `config.toml [tools]`                 | yes, quality tool             |
| renovate        | 45.38.0   | 45.52.0 (12-25T08:49Z)    | `config.toml [vars] renovate_image`   | yes, Renovate runner image    |
| jdx/mise-action | 5.6.1     | 5.7.0 (12-23T23:46Z)      | `toolchains.cue githubActions.mise`   | yes, CI setup step            |
| jdx/mise        | 2026.12.9 | 2026.12.18 (12-25T10:46Z) | `toolchains.cue miseVersion`          | yes, mise release CI installs |

The pre-move read admitted Renovate 45.51.3 (12-25T01:56Z) and mise 2026.12.17
(12-24T22:37Z). The readings written after the moves (2026-12-26T10:45:47Z and
11:25:44Z) recorded Renovate's admitted release as 45.52.0 (12-25T08:49Z) and
mise's as 2026.12.18 (12-25T10:46Z); their pins, the Renovate digest and the CI
projection moved to those releases. The newest releases the reading names,
Renovate 45.54.4 (2026-12-26T07:49Z) and mise 2026.12.19 (2026-12-26T10:46Z),
stay out.

## Goals / Non-Goals

**Goals:** move the six held pins to the releases the reader admits, refresh the
lock and CI projections from those declarations, and leave the reading recorded
and the tree's checks green.

**Non-Goals:** any pin the reading does not admit (Renovate 45.54.4, mise
2026.12.19); removing the `[hold]` policy entries; a Python or ETHOS move.

## Decisions

### D1. Take exactly the admitted release of each held pin

The reader is the one statement of the age rule. A newer release still inside
the window does not enter the tree on a judgement call.

### D2. Each declaration moves with its own owner

`node`, `uv` and `cue` live in `.config/mise/config.toml [tools]`; `uv` also
pins `.config/mise/uv.toml required-version`, which must match; the Renovate
image lives in `[vars] renovate_image` with its digest; the CI action commit
and `miseVersion` live in `.config/ci/graph/toolchains.cue`. The new action
commit is the v5.7.0 tag commit `c722c743dbd892aaee8cd40b27c07c71f159aa28`
(read from `git ls-remote`), and the new image digest is
`sha256:3d0dc5c3bd2a87dec65df7c7077b3f11d4218454db54036dedbbb47f5ec552d9`
(read from the ghcr registry manifest of tag 45.52.0).

### D3. Lock and projections are regenerated, not edited

`mise lock --upgrade` rewrites `mise.lock` with provenance verification, and
`python -m tools.ci.project --write` regenerates the CI text projections from
`toolchains.cue`. Neither file is edited by hand.

### D4. The reading is rewritten after the moves

`mise run supply:write` writes `docs/evidence/supply-reading.json`, which the
offline check reads: an absent, older or foreign reading fails. The Change ends
with that write, not with a hand-edited file.

### D5. The moves are recorded in the Unreleased changelog

`CHANGELOG.md` records the six moves under `## [Unreleased]`; the next release
carries them.

## Risks / Trade-offs

- [a minor uv move changes behaviour of locked commands] → `mise run bootstrap`,
  `uv sync --locked --check --all-groups` and `mise run quick` run on the moved
  toolchain before archive; rollback is reverting the declarations and lock.
- [mise 2026.12.18 changes mise's own behaviour] → the same checks run under it,
  and the ETHOS proof installs with it.
- [a new image digest drifts from the tag] → the reading records the digest row
  and the next refresh reports a move if the tag resolves elsewhere.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered with two Important findings and three Minor, each answered:

1. `tests/forge/workflows/test_supply.py` still asserted `miseVersion` 2026.12.9
   for the commit-admission job. It now asserts 2026.12.18, and the flagged test
   files pass (27 passed).
2. The reading written after the moves (10:45:47Z) recorded Renovate's admitted
   release as 45.52.0 while the pin stood at 45.51.3. The pin and its digest
   moved to 45.52.0; the next reading (11:25:44Z) recorded mise's admitted
   release as 2026.12.18, so `miseVersion`, the projection and the test moved to
   2026.12.18. The reading of 11:31:21Z has current equal to admitted for all
   six pins.
3. The newest releases named in the proposal and design came from different
   readings; the text now names the reading each value comes from.
4. The comment in `tests/forge/test_dependency_proposals.py` cited Renovate's
   schema 45.38.0; it now says 45.52.0.
5. The uv risk mitigation named `mise run bootstrap` and
   `uv sync --locked --check --all-groups`, which no task recorded; task 2.1
   records both runs.

Checked and correct: the six declarations, `mise.lock` across its platforms,
the five `jdx/mise-action` uses in the projection, the digest and commit sha,
the reading's counts, `skip_specs`, the task statuses and the changelog entry.
