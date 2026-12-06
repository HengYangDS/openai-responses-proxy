## 1. Release record

- [ ] 1.1 Move every pin whose newest stable release has passed the release
      age, with its lock and projections (D2). Done when, on the lane head,
      `uv lock --check` passes, `python -m tools.ci.project` reports no drift,
      the `dependencies:check` task passes and the quality session passes.
- [ ] 1.2 Set `VERSION` to `8.0.3` and move the Unreleased entries to
      `## [8.0.3] - 2026-12-06`, with the supply sentences naming the versions
      8.0.3 carries (D1, D3). Done when
      `tools.release.metadata --prepare-release` reports 8.0.3 OK.
- [ ] 1.3 Have one fresh independent reviewer review 1.1 and 1.2. Done when
      every finding is answered in the lane or in this design.

## 2. Publication

- [ ] 2.1 Create `v8.0.3` on the release commit with `ethos land --release`
      and publish it to both Forges (D4). Done when each Forge's tag CI has
      passed its required jobs on the release commit.
- [ ] 2.2 Take the bundle from the GitHub tag run and publish it to both Forges
      with `both`, GitLab through `--gitlab-credential-kind glab` (D4). Done
      when `verify --json` prints `"verified":true`.
