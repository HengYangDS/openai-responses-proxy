# Proposal

## Why

The supply rule asks every change to move each declared pin at its close, and
says nothing of the packages that only a lock pins. The policy notes elsewhere
that a lock refresh moves them, but no step of the close runs one. So the
refresh before 8.0.4 read the declared pins alone, left `virtualenv` 21.16.0
out of `uv.lock` although it had passed the release age, and the 8.0.4
Changelog said that neither lock took a newer release. `publication-inputs-doc`
took that release and recorded the miss; this Change closes the gap in the rule
so that the next close does not repeat it.

## What Changes

- `docs/governance/release-and-change-policy.md`: the refresh at a change's
  close also runs `uv lock --upgrade` and `npm update --package-lock-only`,
  which apply the release age themselves.
- `CONTRIBUTING.md`: the close order of a source-only Change names the lock
  refresh.
- `release-governance`: the requirement "Dependency updates follow release age
  and kind" and its scenario "A Change reaches its close" add the lock refresh.
- This Change's own close follows the rule: the npm lock moves sixteen patch
  releases that had passed the age, fifteen `@inquirer` packages and
  `fast-wrap-ansi`, all reached through OpenSpec. npm's dry run had reported that
  lock as up to date, so the Unreleased entry that said it took nothing is
  corrected.
- `## [Unreleased]` in `CHANGELOG.md` records the rule under `### Changed`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: a Change's close refreshes both locks as well as its
  declared pins.

## Impact

Only the maintainers' close procedure changes: two more commands, each of which
took a few seconds on 2026-12-07. The npm lock's moves are development tools
that no release asset carries. No source, command, workflow or release asset
changes.
