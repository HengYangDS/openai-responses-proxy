# Proposal: Rebind ETHOS 0.3.0-beta.2

## Why

ETHOS 0.3.0-beta.2 was published on 2026-12-27 at 06:30:48 UTC as a pre-release, tagged
`v0.3.0-beta.2` (annotated tag `98945d50`, peeling to `86314cde33b8`), with the release declaration
`ethos-0.3.0-beta.2.mise.toml`. The owner's rule R-68 asks every governed repository to move its
pin to each new ETHOS release at once. This repository pins ETHOS 0.3.0-beta.1.

## What Changes

- Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.1 to 0.3.0-beta.2 and
  regenerate `.config/mise/mise.lock` with native `mise lock` for the declared platform.
- Rebind the repository runtime to 0.3.0-beta.2 through `ethos hook install`.
- Record the move under `Unreleased` in `CHANGELOG.md`.

**BREAKING**: none. No product behavior or specification requirement changes.

Out of scope: any third-party supply upgrade; the Lane's retirement, which follows landing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The pin names the ETHOS product version; `.openspec.yaml` sets `skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `CHANGELOG.md`, and the host's runtime
binding.
