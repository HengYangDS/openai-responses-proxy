# Design

## Context

`CHANGELOG.md` lists under `## [Unreleased]` one `### Changed` bullet per
Change: `move-mise-to-2026-12-5`, `ethos-beta-14-supply` and `supply-refresh`,
which moved pins, and `unacquired-hosted-job`, which documented the Forge
operations guide. Commit `0f56935c` inserted the `supply-refresh` bullet at the
top; `git log -- CHANGELOG.md` shows every earlier entry appended below the one
before it. Each supply entry ends with the releases its reading held back, in
the present tense, with the reading's time. `CONTRIBUTING.md` lists the
changelog rules and says nothing about either the order or the tense.

## Goals / Non-Goals

**Goals:** the section states each fact once, in the tense its evidence
supports; its order is the order in which the entries were written; the rules
that a Change follows when it writes an entry say both.

**Non-Goals:** changing what any earlier entry says it moved, the reading that
produced a held list, or the release age.

## Decisions

### D1. Attribute a held list to its reading, never rewrite it

The held list of an entry is a record of a decision taken at a reading, so the
sentence names that reading as a supply reading, with its time: "at the supply
reading of T, … were younger than the age". Naming its kind matters because a
bullet may cite other readings, such as the macOS runner's Mise version. The
past tense keeps the record exact and stops it from reading as a claim about
today, which a later bullet or the passing of time falsifies. Rewriting the
list to today's state would erase what that Change decided and why, and
dropping it would lose the release that was held. No name or time changes. The
same holds for the newest entry: it is a record from the day it is written, not
a live view.

### D2. Append, as the section already does

The newest bullet moves to the end of `### Changed`. The section's existing
order is chronological append by commit, which a reader can check against
`git log`; introducing a second order for one bullet makes the section
unreadable as a record.

### D3. Take the close reading's move in this Change

The release policy makes every Change take the moves its close reading admits.
The supply reading of 2026-12-09T05:46:27Z admitted Renovate 45.20.4, so
`vars.renovate_image` carries its tag and the index digest `ad8bb420…` read from
`ghcr.io`, and both dependency-policy tasks pass against that digest. That
reading's output was not kept; the reading kept for the record is the one of
2026-12-09T06:17:20Z, which admits no further move, and the new entry's held
list is the one it reported. Renovate 45.20.5 passes the age at
2026-12-09T08:14:04Z, so a reading taken after that time admits it and the
archive takes it.

### D4. Declare both conventions where entries are written

`CONTRIBUTING.md`'s changelog rules are the one place a Change reads before it
writes an entry. Adding the append order and the past-tense held list there
fixes the cause instead of this instance, so that the next supply entry is
written right the first time.

## Risks / Trade-offs

- [a reader wants the current held list] → the newest entry carries the latest
  reading's list with its time; what is younger than the age today is read from
  the supply, not from the changelog.
- [the wording change touches text another Change wrote] → only the tense, the
  attribution and one unfollowable local path change; every release name and
  reading time stays, and the proposal says so.
