# Proposal

## Why

Thirty commits wait on `dev` since 8.0.4 with no release recording them: the
lock-refresh rule, the Mise move to 2026.12.4 (after the runner revert and
re-land), the Renovate move to 45.16.3, and the Forge operations guide
correction. None of them touches `src/`, so the payload is the one 8.0.4
shipped; the release records the repository's own behaviour. The standing
supply policy also asks a release to refresh the declared supply.

## What Changes

- `VERSION` becomes 8.0.5 and the Unreleased entries move under
  `## [8.0.5] - 2026-12-08`.
- The supply reading at the release head reports one admissible move, Renovate
  45.16.3 to 45.17.1 (published 2026-12-07T01:52:10Z), and this release takes it;
  every later Renovate release, through 45.20.3, is younger than the age. Mise
  2026.12.4 was taken today and 2026.12.5 is held until 2026-12-08T11:53:31Z,
  when its own age passes; that later move is its own Change.
- The predecessor fixture's admission runs locally against the published 8.0.4
  asset before the proof, as every change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: this Change records a release and refreshes declared supply. Each change
it carries is stated by the Change that made it.

## Impact

The payload is the one 8.0.4 shipped apart from the `VERSION` string it
carries. The rule, the guide and the pins live in the repository, not in the
sdist, the wheel or the bundle.
