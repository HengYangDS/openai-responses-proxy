# Proposal

## Why

ETHOS 0.2.0 is the first stable ETHOS release: tag `v0.2.0`, published
2026-12-23T05:15:52Z. This repository pins 0.2.0-beta.18.

The repository's release age holds every pin for 24 hours, ETHOS's included,
although ETHOS sets no wait for its own releases and names each repository's
own exemption list as the place to say so. The beta.18 move therefore needed a
one-time waiver, and 0.2.0 would need another. The owner decided on 2026-12-23
that the managed repositories exempt ETHOS (「ethos 应该是被各个被纳管仓库豁免的」)
and that this move happens now.

## What Changes

- `.config/mise/config.toml`: `minimum_release_age_excludes` names
  `github:HengYangDS/ethos`; the ETHOS pin moves to `0.2.0`, and `mise.lock`
  records its platform entries.
- `tools/quality/supply.py`: the supply reading takes a pin that the list names
  at publication, and orders a pre-release pin below its stable release instead
  of failing on it.
- `docs/governance/release-and-change-policy.md` and the `release-governance`
  specification: one named exemption list, held to ETHOS.
- `CHANGELOG.md` and the supply reading of this Change's close.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: a pin that the tool configuration's own exemption list
  names is taken at publication; every other pin keeps the release age.

## Impact

No product source, command, workflow or release asset changes. Lanes and proofs
in every worktree of this repository run ETHOS 0.2.0 once its runtime is
selected, and hosted jobs run it once the lock is published. The 24-hour age and
every other resolver's setting stay as they are. Out of scope: the exemption in
other repositories, which each declares through its own Change.
