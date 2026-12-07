# Proposal

## Why

Two fixes wait on `dev` with no release recording them: the `glab` credential
kind reads its login from whichever stream `glab` writes it on, and the
architecture gate tells a product package by the module source below it rather
than by the directory's name. 8.0.3 shipped the first defect and its tag names
`ebe03ddd`; a published tag is not rewritten, so the repair reaches a later
release rather than that one. Both repairs live in `tools/`, which neither the
sdist, the wheel nor the bundle carries, so this release records them for the
repository's own tooling instead of putting them in the payload. The standing
supply policy also asks every change to refresh the supply at its close, and one
pin moved.

## What Changes

- `VERSION` becomes 8.0.4 and the Unreleased entries move under
  `## [8.0.4] - 2026-12-07`.
- The local dependency-policy tasks move to Renovate 45.16.0, the newest release
  past the repository's 24-hour and 30-minute age; every Renovate release after
  it, through 45.17.1, is younger than the age. No other comparable pin has a
  newer admitted release, and neither lock took one.
- The predecessor fixture's admission runs locally against the published 8.0.3
  asset before the proof, as every change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: this Change records a release and refreshes declared supply. Each fix it
carries is stated by the Change that made it.

## Impact

The payload is the one 8.0.3 shipped, apart from the `VERSION` string it
carries: both repairs are repository tooling, and neither the command line,
client addressing nor the supported platforms move. Installing or upgrading
8.0.4 on this host is not part of this Change and waits for the owner's separate
word.
