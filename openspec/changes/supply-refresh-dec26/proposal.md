# Proposal

## Why

The supply reader at 2026-12-25T21:35:03Z admits one move past the 24-hour
release age plus Renovate's 30-minute buffer and holds the rest:

- `cyclopts` 5.9.0 → 5.10.0, a `[project]` dependency frozen into the native
  asset; its release is 2026-12-24T21:03:41Z, so it is due from
  2026-12-25T21:33:41Z.

The other seven held inputs are host-managed pins (node, uv, cue, Renovate,
`jdx/mise-action`, `jdx/mise`) that move with a toolchain Change, plus `nox`
(newest 2026.12.24 released 2026-12-25T04:33Z, still inside the age window).

## What Changes

- `pyproject.toml`: `cyclopts==5.10.0`; uv's lock refreshes under its own age.
- `docs/evidence/supply-reading.json` is rewritten by `mise run supply:write`
  after the move, so the recorded reading names what the tree holds.
- `CHANGELOG.md` records the move under `## [Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and the Change sets `skip_specs`.

## Impact

One runtime dependency moves by a minor version. No payload shape, CI job,
service or client-facing behavior changes.
