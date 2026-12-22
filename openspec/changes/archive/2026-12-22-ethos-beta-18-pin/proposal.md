# Proposal

## Why

ETHOS 0.2.0-beta.18 is the newest ETHOS release: tag `v0.2.0-beta.18` at commit
`75c0a7de` (2026-12-22 13:13 CST). It adds the Screen Surface reporting
obligation that beta.15 lacks: the repository paradigm reports a tracked source
file that writes standard output or standard error outside the `[screen] modules`
declared in `.ethos/profile.toml`, or prints a compact JSON document on standard
output even inside one, and reports a declared entry that names no tracked path.
This repository pins 0.2.0-beta.15 in `.config/mise/config.toml`.

The repository declares a 24-hour release age (`minimum_release_age` in
`.config/mise/config.toml`), and Renovate's 30-minute buffer would admit this
release one day after publication. The owner waived the age for this one pin on
2026-12-22 (「今天升（豁免一次）」); design D1 records the waiver and its scope.
Nothing in the tree changes the declared age.

## What Changes

- `.config/mise/config.toml`: the ETHOS pin moves to `0.2.0-beta.18`, written by
  beta.18's `ethos lane repair-paradigm --pin`; `mise.lock` records beta.18's
  platform entries.
- `.ethos/profile.toml`: a new optional `[screen]` section declares the tracked
  module that owns this product's screen output.
- `CHANGELOG.md`: `## [Unreleased]` records the pin move.
- The close supply refresh: the reading and the moves it names.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change moves a pin, adds one profile declaration and a changelog
entry, so its `.openspec.yaml` sets `skip_specs`.

## Impact

No source, command, workflow shape or release asset changes. Lanes and proofs
in every worktree of this repository run beta.18 from the moment the lock lands,
and hosted commit admission runs it once that lock is published. A local proof
is not hosted CI, and neither is a publication or installation of this product.
Out of scope: the ETHOS release itself and every beta.18 obligation that this
repository does not report.
