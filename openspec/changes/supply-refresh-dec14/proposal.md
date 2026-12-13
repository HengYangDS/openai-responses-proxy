# Proposal

## Why

The supply reading taken in this lane at 2026-12-13T22:11:46Z names five moves that
the release age now admits, and the repository's rule is to take every admitted move
rather than leave it behind:

- `filelock` 4.5.1 → 4.5.2, a runtime dependency; 4.5.3 is still inside the age.
- `@fission-ai/openspec` 2.4.0 → 2.4.1.
- Renovate's dependency-policy image 45.30.4 → 45.30.9.
- Mise 2026.12.5 → 2026.12.7 at the GitLab image, which GitHub installs too.
- Two entries of `uv.lock`: `python-discovery` 1.9.11 → 1.9.12 and `virtualenv`
  21.17.4 → 21.17.5.

Mise 2026.12.7 passed the age on 2026-12-13, but the reading held it because the
GitLab macOS runner's own Homebrew Mise read 2026.12.5, and `min_version` may not
exceed the Mise any runner runs. The owner decided to upgrade that runner, and at
2026-12-13T21:44Z it was upgraded; it now reads `2026.12.7 macos-arm64 (2026-12-12)`,
so the hold is lifted and the floor may move with the image.

## What Changes

- `pyproject.toml` and `uv.lock`: `filelock==4.5.2`; the lock refreshes under its own
  age, which moves `python-discovery` and `virtualenv` with it.
- `package.json` and `package-lock.json`: `@fission-ai/openspec` 2.4.1, and the
  lock's `skills` 1.9.1, which OpenSpec 2.4.1 requires exactly.
- `.config/mise/config.toml`: `vars.renovate_image` moves to 45.30.9 at the index
  digest the registry reports; `min_version` moves to 2026.12.7 with its comment
  naming the runner reading that admits it.
- `.config/ci/graph/toolchains.cue`: `gitlabMiseImage` moves to
  `ghcr.io/jdx/mise:2026.12.7-debian` at its index digest; `miseVersion` follows the
  tag, and both CI projections are regenerated from the CUE source.
- `docs/evidence/supply-reading.json`: rewritten after the moves, and read again
  immediately before the archive (task 3.4).
- `CHANGELOG.md`: `## [Unreleased]` names the moves, the runner upgrade that admits
  Mise, and every release still younger than the age.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change moves pins, locks and generated CI projections, so its
`.openspec.yaml` sets `skip_specs`.

## Impact

`filelock` is a runtime dependency, so the installed payload changes when a release
carries this Change; the Change itself releases and installs nothing. Every CI job
that runs Mise runs 2026.12.7 once this lands. The GitLab macOS runner is shared by
other repositories in the same guest; their own pipelines are their acceptance, not
this Change's.
