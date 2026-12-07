# Proposal

## Why

`lock-refresh-at-close`'s close moved the GitLab Mise image and `jdx/mise-action`
to 2026.12.4 and `min_version` with them. The GitLab macOS job does not run in
that image: it runs the runner's own Mise, which is 2026.12.3, so
`mise install --locked` refused the job with `mise version 2026.12.4 is
required, but you are using 2026.12.3` (job 93870, 2026-12-07T12:18:37Z), and
pipeline 21769 failed seven seconds in.

## What Changes

- `.config/mise/config.toml`: `min_version` returns to 2026.12.3, the Mise the
  macOS runner runs, and its comment states the rule and the reading.
- The GitLab Mise image and `jdx/mise-action` return to 2026.12.3 too, so every
  job of a pipeline runs one Mise; the 2026.12.4 move waits for the runner's own
  upgrade.
- `CHANGELOG.md` records the move as held and names what releases it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes configuration only, and its `.openspec.yaml` sets
`skip_specs`.

## Impact

No source, command, workflow or release asset changes. The revert restores the
Mise pin that 8.0.4 shipped.
