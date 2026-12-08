# Proposal

## Why

A supply reading at 2026-12-08T12:11:06Z reports Mise 2026.12.5 as the release
this repository may take now: it was published 2026-12-07T11:23:31Z, so the
24-hour release age plus Renovate's 30-minute buffer admits it from
2026-12-08T11:53:31Z. The one Mise installation that runs a job outside the
image, the GitLab macOS runner's own Homebrew Mise, reports
`2026.12.5 macos-arm64 (2026-12-07)`, and the developer host's own Mise reports
the same. `min_version` may not exceed the Mise a runner runs, and that runner
does not trail now.

The same reading admits two moves that the close refresh takes with it:
Renovate's dependency-policy image 45.17.1 → 45.19.0, published
2026-12-07T11:35:04Z and past the age from 12:05:04Z, and the npm lock's
`brace-expansion` 5.1.2 → 5.1.4. Every Renovate release after 45.19.0, through
45.20.7, ty 1.3.0 and `jdx/mise-action` 5.6.0 remain inside the age; Renovate
45.19.1 passes it at 2026-12-08T13:39:48Z, so the reading is taken again before
the archive.

## What Changes

- `.config/ci/graph/toolchains.cue`: `gitlabMiseImage` moves to
  `ghcr.io/jdx/mise:2026.12.5-debian@sha256:4f57f4d4…`. `miseVersion` follows
  the tag to 2026.12.5, so GitHub installs the same release. `jdx/mise-action`
  stays at v5.5.0: its own 5.6.0 is younger than the age, and a Mise release
  changes neither the action's code nor the image the pin names.
- `.config/mise/config.toml`: `min_version` moves to 2026.12.5, with the
  comment naming the runner reading that admits it; `vars.renovate_image`
  moves to `ghcr.io/renovatebot/renovate:45.19.0@sha256:b67ab160…`.
- `package-lock.json`: the lock refresh moves `brace-expansion` 5.1.2 → 5.1.4.
- `CHANGELOG.md`: `## [Unreleased]` records the moves and the releases still
  younger than the age.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes configuration and one lock, and its `.openspec.yaml`
sets `skip_specs`.

## Impact

No source, command, workflow shape or release asset changes. Every CI job that
runs Mise runs 2026.12.5; jobs that run in uv images or with setup-uv alone are
unchanged. The dependency-policy tasks run Renovate 45.19.0 from its pinned
digest; development keeps Mise 2026.12.5 as its floor.
