# Proposal

## Why

`mise-min-version-follows-runner` kept the Mise pin at 2026.12.3 because the
macOS runner's own Mise was 2026.12.3, and `min_version` may not exceed the Mise
that a runner runs. That runner is this host, and its Mise is 2026.12.4 now: the
Homebrew install reports `2026.12.4 macos-arm64 (2026-12-06)`, and a shell using
the runner's own PATH (`/opt/homebrew/bin` first, login and non-interactive)
resolves the same binary. The constraint that held the move is gone.

## What Changes

- `.config/ci/graph/toolchains.cue`: the GitLab Mise image returns to
  `ghcr.io/jdx/mise:2026.12.4-debian@sha256:b761c6a3…`, and `jdx/mise-action`
  follows through the rendered `miseVersion`.
- `.config/mise/config.toml`: `min_version` returns to 2026.12.4, with the
  comment naming the runner reading that admits it.
- `CHANGELOG.md`: the held sentence becomes the move, with the reading.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes configuration only, and its `.openspec.yaml` sets
`skip_specs`.

## Impact

No source, command, workflow or release asset changes. The move restores what
`lock-refresh-at-close`'s close attempted; the difference is that the runner now
runs the release the pin names.
