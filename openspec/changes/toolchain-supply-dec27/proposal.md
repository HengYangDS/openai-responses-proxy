# Proposal

## Why

The supply report of 2026-12-26T23:23:06Z (conversation record; 46 rows, 0 moves
due, 6 held) showed one host-managed pin standing behind its admitted release:
`renovatebot/renovate` 45.52.0, admitted 45.53.0. The committed reading of
2026-12-26T23:31:25Z after the move records 0 moves and 6 held with current
equal to admitted for all six. The other five held pins
equal their admitted releases. Under C-48 and the `[hold]` policy the Renovate
image moves with a toolchain Change, not with a relay Change.

## What Changes

- `.config/mise/config.toml`: `vars.renovate_image` moves to
  `ghcr.io/renovatebot/renovate:45.53.0` with its digest
  `sha256:f547723781f99f299128c8797ac3fb903648c98892f0e69e34c04c6c73a4b872`.
- `docs/evidence/supply-reading.json` is rewritten by `mise run supply:write`
  after the move, so the recorded reading names what the tree holds.
- `CHANGELOG.md` records the move under `## [Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and the Change sets `skip_specs`.

## Impact

The Renovate runner image moves by a patch version. No payload shape, service
or client-facing behavior changes.
