# Tasks

## 1. Restore one Mise for every job

- [ ] 1.1 Return `min_version` to 2026.12.3 in `.config/mise/config.toml`. Done
      when the file reads 2026.12.3 and its comment states the rule and the
      reading from the runner (job 93870, 2026-12-07T12:18Z).
- [ ] 1.2 Return the GitLab Mise image and `jdx/mise-action` to 2026.12.3 by
      editing `toolchains.cue` and re-rendering the projections. Done when
      `python -m tools.ci.project` reports no drift and `git diff` touches only
      the two projection files' Mise pin.
- [ ] 1.3 Record the held move in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry says the image stays at 2026.12.3 until the macOS runner's own
      Mise is upgraded, and names the reading.

## 2. Verify the Change

- [ ] 2.1 Run the fast gates on the head: `mise run quick`, the governance and
      quality sessions, and `openspec validate --all --strict`. Done when each
      exits zero.
- [ ] 2.2 Archive the Change in its lane, run the ETHOS full proof of the
      archived head under one host ticket, and land it on both Forges. Done when
      each Forge's dev pipeline passes.
