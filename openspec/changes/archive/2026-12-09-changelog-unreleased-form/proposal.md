# Proposal

## Why

The `## [Unreleased]` section, which ships as the next release's record, now
holds four `### Changed` bullets. Each supply entry recorded, in the present
tense, which releases were then younger than the 24-hour release age, and the
oldest says that the local tasks use Renovate 45.19.0. Since later Changes moved
ty, `jdx/mise-action` and Renovate, two of those bullets say that ty 1.3.0 and
`jdx/mise-action` 5.6.0 are younger than the age, immediately below the bullet
that moves them: the section contradicts itself on the face of the release it
will describe. The newest bullet was also inserted at the top, while every
earlier entry was appended at the bottom. `CONTRIBUTING.md`'s changelog rules
state neither convention, so each Change has been free to repeat the defect.

A reader of a released changelog should be able to trust one statement per
fact; a record whose past reading is written as a present claim cannot be
trusted, and a section read newest-first against its own append order is easy
to misread.

## What Changes

- `CHANGELOG.md`, `## [Unreleased]`: the bullet of `supply-refresh` moves to
  the end of `### Changed`, the order in which the entries were written.
- The `move-mise-to-2026-12-5`, `ethos-beta-14-supply` and `supply-refresh`
  bullets state their held releases as what their named supply reading
  reported, in the past tense with the reading's time, and the oldest says that
  the local tasks move to Renovate 45.19.0 instead of using it. No release name
  or reading time is dropped or added. The `supply-refresh` bullet drops its
  pointer to an ignored local folder, which a release's reader cannot follow.
- `.config/mise/config.toml`: the close refresh moves `vars.renovate_image` to
  `ghcr.io/renovatebot/renovate:45.20.4@sha256:ad8bb420…`, the newest release
  past the age; `CHANGELOG.md` records it, with its held list in the same past
  form, and uv's and npm's locks did not move.
- `CONTRIBUTING.md`, Release: the changelog rules gain the two conventions, so
  that a new entry is appended at the end of its type and a held list is stated
  as what its named reading reported.

No product code, gate, workflow or release asset changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `.openspec.yaml` sets `skip_specs`.

## Impact

The text of `CHANGELOG.md` under `## [Unreleased]`, the changelog rules in
`CONTRIBUTING.md`, and the Renovate image that the local
`mise run dependencies:check` and `dependencies:inspect` tasks run. A local
proof covers them; hosted CI, publication, installation and runtime acceptance
are untouched, and this Change claims no result on any of them. Out of scope:
the release age, the refresh rule, whether a supply move belongs in the
changelog at all, and the content of the earlier entries other than the tense,
the attribution of their held lists and the one local path.
