# Proposal

## Why

A supply reading at 2026-12-09T00:19:29Z reports four admissible moves at the
repository's 24-hour release age plus Renovate's 30-minute buffer: ty 1.2.0 →
1.3.0, `jdx/mise-action` 5.5.0 → 5.6.0, Renovate's dependency-policy image
45.20.1 → 45.20.2, and the uv lock's `pyinstaller-hooks-contrib` 2026.10 →
2026.11. The reading taken immediately before the archive, at
2026-12-09T01:22:07Z, admits one more — Renovate 45.20.3 — and the Change
carries it too. The release policy requires every Change to take the moves its
close reading admits, and a hand refresh and a Renovate proposal must agree on
what has passed the age. Both readings are kept in
`build/runtime/work/supply-reading/`.

## What Changes

- `pyproject.toml`: the `quality` group's `ty` moves from 1.2.0 to 1.3.0, which
  uv checks against the declared age; `uv.lock` follows, and also moves
  `pyinstaller-hooks-contrib` 2026.10 → 2026.11 under the release group.
- `.config/ci/graph/toolchains.cue`: `githubActions.mise` moves from
  `jdx/mise-action@7e2b3c3d…` (v5.5.0) to
  `jdx/mise-action@138657d3…` (v5.6.0), and the workflows are re-rendered from
  that declaration; only `verify.yml`, whose four jobs install Mise through the
  action, changes. The action's `version` input stays
  `2026.12.5`, so the Mise the action installs does not change.
- `.config/mise/config.toml`: `vars.renovate_image` moves to
  `ghcr.io/renovatebot/renovate:45.20.3@sha256:731131c2…`.
- `CHANGELOG.md`: `## [Unreleased]` records the moves and the releases that
  remain younger than the age.

No source, command, gate or release asset changes: `pyinstaller-hooks-contrib`
supplies the build hooks PyInstaller runs, and it moves for packages this
product does not bundle, so the executable keeps the same modules. No
**breaking** change: the product's interfaces, CLI, payload and supported
platforms are untouched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change moves dependency pins and one lock and changes no
spec-level behavior, so its `.openspec.yaml` sets `skip_specs`.

## Impact

The Python quality session runs ty 1.3.0, a minor release within 1.x; its
1.3.0 notes carry one breaking change confined to Django model inference,
which this repository does not use. Every GitHub job
that installs Mise through `jdx/mise-action` runs the action's 5.6.0 code and
still installs Mise 2026.12.5. The dependency-policy tasks use Renovate 45.20.3
from its pinned digest, so that digest must be present locally: those tasks run
`docker --pull=never`.

Out of scope: the release age, the refresh rule, how the dependency-policy
tasks run, and any source or product behavior.
