# Proposal

## Why

The supply reading of 2026-12-09T08:34:27Z admits exactly one move: Renovate
45.20.5, published 2026-12-08T07:44:04Z, whose 24-hour release age plus
Renovate's 30-minute buffer ended at 2026-12-09T08:14:04Z. The pin
`vars.renovate_image` still names 45.20.4, so the local dependency-policy tasks
run a release that the repository's supply policy already admits a successor
for. No other declared pin moved in that reading.

## What Changes

- `.config/mise/config.toml`: `vars.renovate_image` moves to
  `ghcr.io/renovatebot/renovate:45.20.5@sha256:e9ce973f…`, whose index digest
  the pin carries. The image at that digest was pulled, and
  `mise run dependencies:check` and `dependencies:inspect` re-ran offline
  against it.
- `CHANGELOG.md`, `## [Unreleased]`: one new entry at the end of `### Changed`
  records the move, that `uv lock --upgrade` and `npm update --package-lock-only`
  changed neither lock, and the held list of the reading
  of 2026-12-09T08:34:27Z, in the past form that
  `changelog-unreleased-form` declared: every Renovate release after 45.20.5,
  through 45.24.4, filelock 4.4.1 and Python 3.14.11.

No product code, gate, workflow or release asset changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `.openspec.yaml` sets `skip_specs`.

## Impact

The image that the local `mise run dependencies:check` and
`dependencies:inspect` tasks run, and the text of `CHANGELOG.md` under
`## [Unreleased]`. The ETHOS full proof of the archived head is this Change's
check; hosted CI, publication, installation and runtime acceptance are
untouched, and this Change claims no result on any of them. Out of scope: the release age, the refresh rule, the
lock files other than proving they did not move, and every pin other than
`vars.renovate_image`.
