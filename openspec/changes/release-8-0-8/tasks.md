# Tasks

## 1. Record the release

- [ ] 1.1 Set `VERSION` to 8.0.8. Done when `VERSION` names it and `tools.release.metadata --prepare-release`
      accepts the tag that names it.
- [ ] 1.2 Record 8.0.8 in `CHANGELOG.md` under `## [8.0.8] - 2026-12-13`. Done when `## [Unreleased]` holds no entry
      and the released section states what the six Changes changed and what the supply refresh moved.
- [ ] 1.3 Read the declared supply at the release head and take its admissible moves. Done when the reading kept in
      `docs/evidence/supply-reading.json` reports no move due and `mise run supply` exits 0. The read at
      2026-12-13T13:00:45Z named two moves — `uv` 0.13.14→0.13.15 and the Renovate image 45.30.2→45.30.3 —
      and Renovate 45.30.4 crossed the age while 45.30.3 was being applied, so the newest past-age release is taken.
- [ ] 1.4 Run the predecessor fixture's admission locally against the published 8.0.7 asset, as a change that sets a
      new `VERSION` requires. Done when `admitted_predecessor` runs under pytest without assertion error and its
      reading is kept.

## 2. Verify the release record

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, the Nox quality session,
      `openspec validate --all --strict`, and the dependency-policy gates the pin moves trigger
      (`mise run dependencies:check`, `mise run dependencies:inspect`). Done when each exits zero and
      `--prepare-release` accepts 8.0.8.
- [ ] 2.2 Read one independent review of the Change. Done when every Important finding is answered in `design.md`
      under "Review" and, where it changes the record, in the documents it names.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.8` to the accepted head and publish the tag to both Forges. Done when each Forge holds the tag
      and its tag run passes.
- [ ] 3.2 Build the bundle from the release head, create both Releases with `both --gitlab-credential-kind glab`,
      and read them back with `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`.
