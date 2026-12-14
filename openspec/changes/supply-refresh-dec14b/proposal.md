# Proposal

## Why

The supply reader at 2026-12-14T09:05:59Z admits two moves past the 24-hour
release age and holds the rest:

- `filelock` 4.5.2 → 4.5.3, a `[project]` dependency frozen into the native
  asset; its release is 2026-12-13T04:21:29Z.
- The Renovate image 45.30.9 → 45.32.1, which only runs configuration checks
  and ships nothing. The newest release the registry lists is 45.32.5
  (2026-12-14T01:51:41Z), with 45.32.3 (2026-12-13T20:45:01Z) between it and
  45.32.1; both are younger than the age.

Held besides those, each still inside the window at the reading: `cyclopts`
5.7.6 (released 2026-12-13T16:41:40Z, due from 2026-12-14T17:11Z), `prettier`
3.10.3, `jdx/mise-action` 5.6.1, Renovate 45.32.5, and `HengYangDS/ethos` by its
own pin rule.

## What Changes

- `pyproject.toml`: `filelock==4.5.3`; uv's lock refreshes under its own age.
- `.config/mise/config.toml`: `renovate_image` moves to
  `ghcr.io/renovatebot/renovate:45.32.1@sha256:6206ab20…8516`, the digest the
  registry reports for that tag.
- `docs/evidence/supply-reading.json` is rewritten by `mise run supply:write`
  after the moves, so the recorded reading names what the tree holds.
- `CHANGELOG.md` records both moves under `## [Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and the Change sets `skip_specs`.

## Impact

One runtime dependency moves and the checks' Renovate image moves by digest. No
payload shape, CI job, service or client-facing behavior changes.
