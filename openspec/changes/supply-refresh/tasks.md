# Tasks

## 1. Move the pins and the lock

- [x] 1.1 Move `ty` to 1.3.0 in the `quality` group of `pyproject.toml` and
      refresh `uv.lock` with `uv lock --upgrade` at the declared age. Done when
      the lock's diff shows `ty` 1.2.0 → 1.3.0 and `pyinstaller-hooks-contrib`
      2026.10 → 2026.11 and nothing else moved or removed.
- [x] 1.2 Refresh the npm lock with `npm update --package-lock-only`. Done when
      its diff is read and recorded, empty or not.
- [x] 1.3 Move `githubActions.mise` in `.config/ci/graph/toolchains.cue` to
      `jdx/mise-action@138657d3…` (v5.6.0) and re-render the projections. Done
      when `python -m tools.ci.project` reports no drift and `verify.yml`'s four
      steps name the new commit and still pass `version: 2026.12.5`;
      `admission.yml` carries no `mise-action` step.
- [x] 1.4 Move `vars.renovate_image` to
      `ghcr.io/renovatebot/renovate:45.20.3@sha256:731131c2…`. Done when the
      line carries that tag and digest.
- [x] 1.5 Record the moves in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the four moves and the releases still younger than the age.

## 2. Verify the Change

- [x] 2.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero.
- [x] 2.2 Pull the pinned Renovate digest and run `mise run dependencies:check`
      and `mise run dependencies:inspect`. Done when both exit zero offline.
- [x] 2.3 Re-read the supply immediately before the archive. Done when it
      reports no admissible move; a release that has passed the age by then
      moves first. Done: the reading at 2026-12-09T01:22:07Z admitted Renovate
      45.20.3, which moved in commit 9d789ef1 with its index digest; the
      reading at 2026-12-09T01:32:38Z reports no admissible move.
