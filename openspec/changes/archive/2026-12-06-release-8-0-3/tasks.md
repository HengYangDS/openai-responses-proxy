## 1. Release record

- [x] 1.1 Move every pin whose newest stable release has passed the release
      age or whose digest-pinned image has been rebuilt, with its lock and
      projections (D2). Done when, on the lane head, `uv lock --check` passes,
      `python -m tools.ci.project` reports no drift, the `dependencies:check`
      and `dependencies:inspect` tasks pass and the quality session passes.
      Done in `92829c96` and `91ac1387`: six moves, including the rebuilt
      `python:3.14.10-bookworm` digest and `python-discovery` 1.9.10; every
      check passed on the lane head.
- [x] 1.2 Set `VERSION` to `8.0.3` and move the Unreleased entries to
      `## [8.0.3] - 2026-12-06`, with the supply sentences naming the versions
      8.0.3 carries (D1, D3). Done when
      `tools.release.metadata --prepare-release` reports 8.0.3 OK on the lane
      head. Done in `59a813e4` and `91ac1387`; it reports 8.0.3 OK on
      `91ac1387`.
- [x] 1.3 Run the predecessor fixture's admission locally against the published
      8.0.2 asset before the proof (D4). Done when `admitted_predecessor` from
      `tests.release.compatibility.fixtures` exits without assertion error.
      It admitted 8.0.2 against the published asset and the anchor
      (`build/ethos/proxy-864c4964/predecessor-admission.txt`).
- [x] 1.4 Have one fresh independent reviewer review 1.1 to 1.3. Done when
      every finding is answered in the lane or in this design. The review of
      `e50f4321..b41b04ad` found four Important and three Minor findings, all
      answered in `91ac1387`. A second fresh reviewer then read the whole
      Change `e50f4321..653bcc85`, because the first had stopped before the
      `glab` repair: it found three Important and four Minor findings. The
      Important ones: the repair contradicted the design's own non-goal, now
      stated in What Changes and D6; `D6` claimed the environment-variable
      refusal held when glab's real transcript slips its token past the
      stored-login prefix, now fixed in the parser with the real two-line
      transcript under test; and the whole Change had lacked a review of its
      code, which that review supplies. The Minor ones are answered in D6,
      2.1 and 2.2.

## 2. Publication

- [x] 2.1 Create `v8.0.3` on the release commit with `ethos land --release`
      and publish it to both Forges (D4). Done when each Forge's tag CI has
      passed its required jobs on the release commit.
      `tools.release.metadata --prepare-release` runs on the release commit
      itself before this step. Done on `ebe03ddd`: the tag object `3c1ece8c…`
      names that commit on both Forges, GitHub's tag Verify run passed, and
      GitLab's tag pipeline 21452 passed. The closing commit that archives this
      Change stands after the release commit on purpose, so
      `tools.release.metadata --tag v8.0.3` refuses at the lane head: it binds a
      tag to `HEAD`, and the tag names `ebe03ddd`.
- [x] 2.2 Take the bundle from the GitHub tag run and publish it to both Forges
      with `both`, GitLab through `--gitlab-credential-kind glab` (D4). Done
      when `verify --json` prints `"verified":true`. The first `both` run
      failed on the `glab` kind because `glab 1.135.0` prints its report on
      standard error; D6 records the repair, and the second run created both
      Releases from the same signed bundle. `verify --json` then printed
      `"verified":true` with `"tree_equal":true`, and both Forges list the same
      six asset digests (`build/ethos/proxy-864c4964/verify-8.0.3.json`). A
      read-only `tools.forge.audit` run beside it reports `ok:false` because
      its `--peer` mode authenticates the GitLab remote over HTTP and this host
      holds no such credential; the parity this task accepts is `verify`'s,
      which read both Forges' Releases and assets directly.
