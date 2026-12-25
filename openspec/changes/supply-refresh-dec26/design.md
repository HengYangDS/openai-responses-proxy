# Design

## Context

The release age is 24 hours plus Renovate's 30-minute buffer, and `mise run
supply` reads every declared pin from the file that owns it. Its pre-move read of
2026-12-25T21:35:03Z (conversation record) reported one move due and seven held
across 46 rows; the committed reading of 2026-12-25T21:46:01Z records the move
taken.

| Pin      | Now   | Admissible                     | Source                     | Ships                             |
| -------- | ----- | ------------------------------ | -------------------------- | --------------------------------- |
| cyclopts | 5.9.0 | 5.10.0 (released 12-24T21:03Z) | `pyproject.toml [project]` | yes, frozen into the native asset |

## Goals / Non-Goals

**Goals:** take exactly what the reader admits, leave the reading recorded, and
keep the tree's own check green.

**Non-Goals:** the seven held pins (host-managed node, uv, cue, Renovate,
`jdx/mise-action`, `jdx/mise`; `nox` inside the age window), which move with
a toolchain Change or wait for the next refresh; any pin the reading does not
name.

## Decisions

### D1. Move only what the reader admits

The reader is the one statement of the age rule. A move it does not report is
not taken, so a version that is still young does not enter the tree on a
judgement call.

### D2. uv's lock refreshes under the age

`cyclopts` is a runtime dependency; `mise exec --locked -- uv lock --upgrade`
refreshes the lock under uv's own 24-hour window in `.config/mise/uv.toml`.
Whatever that refresh admits is recorded by D3; anything it does not stays
where it is.

### D3. The reading is rewritten after the moves

`mise run supply:write` writes `docs/evidence/supply-reading.json`, which
`release-governance` names and the offline check reads: an absent, older or
foreign reading fails. The Change therefore ends with that write, not with a
hand-edited file.

### D4. The move is recorded in the Unreleased changelog

`CHANGELOG.md` records the `cyclopts` move under `## [Unreleased]`; the next
release carries it.

## Risks / Trade-offs

- [a lock refresh admits a package younger than the window] → `.config/mise/uv.toml`
  sets `exclude-newer`, and the reading records the lock's own rows.
- [the move is a minor version of a runtime dependency] → the tests exercise the
  CLI through `cyclopts`; `mise run quick` runs on the moved lock before the
  Change is archived, and rollback is reverting `pyproject.toml` and `uv.lock`.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered with two Important findings and three Minor, each answered:

1. The proposal's due time added 25 hours; `cyclopts` 5.10.0 (released
   2026-12-24T21:03:41Z) is due from 2026-12-25T21:33:41Z. Corrected in the
   proposal.
2. The proposal and design named the seventh held pin `ruff`; the reading holds
   `nox` (2026.10.20 -> 2026.12.24, released 2026-12-25T04:33Z, inside the age).
   Corrected in both.
3. The Review section was a placeholder and no task covered the review. Task 2.2
   now records it, and this section carries the answers.
4. The Context cited the pre-move read of 21:35:03Z, which is not in the tree.
   The design now names it as the conversation-record read beside the committed
   reading of 21:46:01Z.
5. D2 said "the same 24-hour window"; it now says uv's own 24-hour window.

Checked and correct: `uv.lock` moves only `cyclopts`; the reading shows 0 moves
due and 7 held with `cyclopts` admitted; the CHANGELOG line fits the
repository's conventions.
