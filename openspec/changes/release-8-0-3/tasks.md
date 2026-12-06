## 1. Release record

- [ ] 1.1 Move every pin whose newest stable release has passed the release
      age or whose digest-pinned image has been rebuilt, with its lock and
      projections (D2). Done when, on the lane head, `uv lock --check` passes,
      `python -m tools.ci.project` reports no drift, the `dependencies:check`
      and `dependencies:inspect` tasks pass and the quality session passes.
- [ ] 1.2 Set `VERSION` to `8.0.3` and move the Unreleased entries to
      `## [8.0.3] - 2026-12-06`, with the supply sentences naming the versions
      8.0.3 carries (D1, D3). Done when
      `tools.release.metadata --prepare-release` reports 8.0.3 OK on the lane
      head.
- [ ] 1.3 Run the predecessor fixture's admission locally against the published
      8.0.2 asset before the proof (D4). Done when `admitted_predecessor` from
      `tests.release.compatibility.fixtures` exits without assertion error.
- [ ] 1.4 Have one fresh independent reviewer review 1.1 to 1.3. Done when
      every finding is answered in the lane or in this design.

## 2. Publication

- [ ] 2.1 Create `v8.0.3` on the release commit with `ethos land --release`
      and publish it to both Forges (D4). Done when each Forge's tag CI has
      passed its required jobs on the release commit.
      `tools.release.metadata --prepare-release` runs on the release commit
      itself before this step.
- [ ] 2.2 Take the bundle from the GitHub tag run and publish it to both Forges
      with `both`, GitLab through `--gitlab-credential-kind glab` (D4). Done
      when `verify --json` prints `"verified":true`.
