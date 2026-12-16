# Proposal

## Why

Five commits wait on `dev` since tag `v8.0.10` (`976d479f`). They carry one
archived Change, `remove-gitlab-forge`, which already set `VERSION` to 8.0.11:
the repository publishes from GitHub alone, reads its supply without a guest,
and runs GitHub's CI on Mise 2026.12.8. `VERSION` and `CHANGELOG.md` name a
release that does not exist until it is published.

The supply reader at the release head reports two moves due and five held, at
2026-12-16T14:07:03Z: the Renovate image 45.35.2 → 45.37.0 and the Mise that
GitHub's CI installs 2026.12.8 → 2026.12.9.

## What Changes

- `## [8.0.11] - 2026-12-16` opens under an empty `## [Unreleased]` in
  `CHANGELOG.md`, recording what `remove-gitlab-forge` changed and what the
  supply refresh moved. `VERSION` stays 8.0.11.
- The release head takes every move the reader admits: the Renovate image
  45.37.0 by the registry's digest and `miseVersion` 2026.12.9 in
  `.config/ci/graph/toolchains.cue`, with the projected workflow regenerated.
- `docs/evidence/supply-reading.json` is rewritten after the moves, so the
  recorded reading names the tree as it stands.
- The predecessor fixture's admission runs locally against the published 8.0.10
  asset before publication, as a Change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release
records is stated by `remove-gitlab-forge`.

## Impact

The payload is 8.0.10's with `VERSION` 8.0.11. No file under `src/` changed
since `v8.0.10`, so the installed proxy behaves as 8.0.10 does. The Renovate
image and the CI's Mise are tooling and do not ship.
