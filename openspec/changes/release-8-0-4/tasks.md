# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.4. Done when `VERSION` names it.
- [x] 1.2 Move the Unreleased entries under `## [8.0.4] - 2026-12-07`. Done when
      `## [Unreleased]` holds no entry and the released section carries both fixes.
- [x] 1.3 Move every declared pin to its newest stable release past the 24-hour
      age. Done when a reading from the declarations reports no admissible move, and
      the Changelog names the version that moved and the one that is younger than the
      age.

## 2. Verify the release record

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, Vale,
      codespell, Nox quality and `openspec validate --all --strict`. Done when each
      exits zero and `--prepare-release` accepts 8.0.4.
- [ ] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.4` to the accepted head and publish it to both Forges. Done
      when each Forge holds the tag and its tag run passes.
- [ ] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`.
