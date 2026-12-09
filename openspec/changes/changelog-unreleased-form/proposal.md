# Proposal

## Why

The `## [Unreleased]` section, which ships as the next release's record, now
holds four `### Changed` bullets. Each was written by its own Change and each
recorded, in the present tense, which releases were then younger than the
24-hour release age. Since `supply-refresh` moved ty, `jdx/mise-action` and
Renovate, two of those bullets now say that ty 1.3.0 and `jdx/mise-action`
5.6.0 are younger than the age, immediately below the bullet that moves them:
the section contradicts itself on the face of the release it will describe.
The newest bullet was also inserted at the top, while every earlier entry was
appended at the bottom.

A reader of a released changelog should be able to trust one statement per
fact; a record whose past reading is written as a present claim cannot be
trusted, and a section read newest-first against its own append order is easy
to misread.

## What Changes

- `CHANGELOG.md`, `## [Unreleased]`: the bullet of `supply-refresh` moves to
  the end of `### Changed`, the order in which the entries were written.
- The `supply-refresh`-era entries of `move-mise-to-2026-12-5` and
  `ethos-beta-14-supply` state their held releases as what their readings
  reported, with the reading's time, instead of as present fact. No name, time
  or release is dropped or added; the capture mechanism of each entry is
  unchanged.
- `.config/mise/config.toml`: the close refresh moves `vars.renovate_image` to
  `ghcr.io/renovatebot/renovate:45.20.4@sha256:ad8bb420…`, the newest release
  past the age at this Change's reading; `CHANGELOG.md` records it, and uv's and
  npm's locks did not move.

No product, command, gate, workflow or release asset changes; the changelog is
reader-facing text.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `.openspec.yaml` sets `skip_specs`.

## Impact

Only the text of `CHANGELOG.md` under `## [Unreleased]`. A local proof covers
it; hosted CI, publication, installation and runtime acceptance are untouched,
and this Change claims no result on any of them. Out of scope: the release age,
the refresh rule, and the content of the earlier entries other than the tense
and the attribution of their held lists.
