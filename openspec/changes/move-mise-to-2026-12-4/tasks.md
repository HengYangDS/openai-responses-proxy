# Tasks

## 1. Move the Mise pin to 2026.12.4

- [ ] 1.1 Move the GitLab Mise image in `.config/ci/graph/toolchains.cue` to
      `ghcr.io/jdx/mise:2026.12.4-debian@sha256:b761c6a3…` and re-render the
      projections. Done when `python -m tools.ci.project` reports no drift and
      `.gitlab-ci.yml` and `.github/workflows/verify.yml` both name 2026.12.4.
- [ ] 1.2 Move `min_version` to 2026.12.4 in `.config/mise/config.toml`. Done
      when its comment names the runner reading: the runner's own PATH resolves
      2026.12.4 in a login and a non-interactive shell.
- [ ] 1.3 Record the move in `## [Unreleased]` of `CHANGELOG.md`. Done when the
      held sentence becomes the move and names the reading.

## 2. Verify the Change

- [ ] 2.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero.
