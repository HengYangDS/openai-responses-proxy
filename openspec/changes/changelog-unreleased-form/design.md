# Design

## Context

`CHANGELOG.md` lists under `## [Unreleased]` one `### Changed` bullet per
Change that moved a pin: `move-mise-to-2026-12-5`, `ethos-beta-14-supply`,
`unacquired-hosted-job` and `supply-refresh`, the last inserted at the top by
commit `0f56935c`. `git log -- CHANGELOG.md` shows every earlier entry appended
below the one before it. Each supply entry ends with the releases its reading
held back, in the present tense, with the reading's time.

## Goals / Non-Goals

**Goals:** the section states each fact once, in the tense its evidence
supports; its order is the order in which the entries were written.

**Non-Goals:** changing what any earlier entry says it moved, the reading that
produced a held list, or the release age.

## Decisions

### D1. Attribute a held list to its reading, never rewrite it

The held list of an entry is a record of a decision taken at a reading; the
reading is named in the same sentence. Saying "at that reading ... were younger
than the age" keeps the record exact and stops it from reading as a claim about
today, which the later bullet falsifies. Rewriting the list to today's state
would erase what that Change decided and why, and dropping it would lose the
release that was held. No name or time changes.

### D2. Append, as the section already does

The newest bullet moves to the end of `### Changed`. The section's existing
order is chronological append by commit, which a reader can check against
`git log`; introducing a second order for one bullet makes the section
unreadable as a record.

### D3. Take the close reading's move in this Change

The release policy makes every Change take the moves its close reading admits,
so the reading at 2026-12-09T05:46:27Z moves `vars.renovate_image` to Renovate
45.20.4, whose index digest `ad8bb420…` was read from `ghcr.io` and whose image
was pulled locally before the two dependency-policy tasks re-ran offline.
`uv lock --upgrade` and `npm update --package-lock-only` moved nothing, read
from their own diffs. This is also what keeps the new entry from repeating the
defect being fixed: the entry that describes the latest state belongs to the
latest Change.

## Risks / Trade-offs

- [a reader wants the current held list] → the newest entry carries it, in the
  present tense, and it sits at the end where the section's latest state is.
- [the wording change touches text another Change wrote] → only the tense and
  the attribution change; every release name and reading time stays, and the
  Change says so in its proposal.
