# Proposal

## Why

Two fixes wait on `dev` with no release carrying them: the `glab` credential
kind reads its login from whichever stream `glab` writes it on, and the
architecture gate tells a product package by the module source below it rather
than by the directory's name. 8.0.3 shipped the first defect; its tag names
`ebe03ddd` and is not rewritten, so the repair can only reach a package through
a new release. The standing supply policy also asks for a reading at each
release, and one pin moved.

## What Changes

- `VERSION` becomes 8.0.4 and the Unreleased entries move under
  `## [8.0.4] - 2026-12-07`.
- The local dependency-policy tasks move to Renovate 45.16.0, the newest
  release past the repository's 24-hour age. Every other declared pin already
  names its newest admitted release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: this Change records a release and refreshes declared supply. Each fix it
carries is stated by the Change that made it.

## Impact

The published payload, the command line, client addressing and the supported
platforms are unchanged apart from the two fixes the release carries.
Installing or upgrading 8.0.4 on this host is not part of this Change and waits
for the owner's separate word.
