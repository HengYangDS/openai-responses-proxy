# Proposal

## Why

A reading of the declarations on 2026-12-07T22:00:04Z reports Renovate 45.16.3
as the newest release past the 24-hour-30-minute age: it was published at
2026-12-06T20:53:44Z. The dependency-policy tasks still pin 45.16.1, and the
owner asked for the move.

## What Changes

- `.config/mise/config.toml`: `vars.renovate_image` moves to
  `ghcr.io/renovatebot/renovate:45.16.3@sha256:6c84e7e5…`.
- `CHANGELOG.md`: the Unreleased sentence that names Renovate 45.16.1 becomes
  45.16.3 and names the releases that remain younger than the age.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes one configuration value, and its `.openspec.yaml`
sets `skip_specs`.

## Impact

The dependency-policy tasks run the newer validator and inspector. No source,
command, workflow or release asset changes. The pinned image has to be present
locally, because the tasks run `docker --pull=never`.
