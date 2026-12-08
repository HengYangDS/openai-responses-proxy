# Tasks

## 1. Move the pins and the lock

- [x] 1.1 Move `gitlabMiseImage` in `.config/ci/graph/toolchains.cue` to
      `ghcr.io/jdx/mise:2026.12.5-debian@sha256:4f57f4d4…` and re-render the
      projections. Done when `python -m tools.ci.project` reports no drift and
      `.gitlab-ci.yml` and `.github/workflows/verify.yml` both name 2026.12.5.
- [x] 1.2 Move `min_version` to 2026.12.5 in `.config/mise/config.toml`. Done
      when its comment names the reading that admits it: the GitLab macOS
      runner's own Homebrew Mise reads 2026.12.5.
- [x] 1.3 Move `vars.renovate_image` to
      `ghcr.io/renovatebot/renovate:45.19.0@sha256:b67ab160…`. Done when the
      line carries that tag and digest.
- [x] 1.4 Refresh the npm lock and read its diff. Done when the only move is
      `brace-expansion` 5.1.2 → 5.1.4.
- [x] 1.5 Record the moves in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the three moves and the releases still younger than the age.

## 2. Verify the Change

- [x] 2.1 Pull the pinned Renovate digest, then run `mise run quick`, the
      governance session, `mise run dependencies:check`,
      `mise run dependencies:inspect` and `openspec validate --all --strict`.
      Done when each exits zero.
- [x] 2.2 Re-read the supply immediately before the archive. Done when it
      reports no admissible move; a Renovate release that has passed the age by
      then moves first, tag and digest.
