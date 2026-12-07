# Tasks

## 1. Restore one Mise for every job

- [x] 1.1 Return `min_version` to 2026.12.3 in `.config/mise/config.toml`. Done
      when the file reads 2026.12.3 and its comment states the rule and the
      reading from the runner (job 93870, 2026-12-07T12:18Z).
- [x] 1.2 Return the GitLab Mise image and `jdx/mise-action` to 2026.12.3 by
      editing `toolchains.cue` and re-rendering the projections. Done when
      `python -m tools.ci.project` reports no drift and `git diff` touches only
      the two projection files' Mise pin.
- [x] 1.3 Record the held move in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry says the image stays at 2026.12.3 until the macOS runner's own
      Mise is upgraded, and names the reading.

## 2. Verify the Change

- [x] 2.1 Run the fast gates on the head: `mise run quick`, the governance and
      quality sessions, and `openspec validate --all --strict`. Done when each
      exits zero.
