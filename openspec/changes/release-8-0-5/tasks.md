# Tasks

## 1. Record the release

- [ ] 1.1 Set `VERSION` to 8.0.5. Done when `VERSION` names it.
- [ ] 1.2 Move the Unreleased entries under `## [8.0.5] - 2026-12-08`. Done when
      `## [Unreleased]` holds no entry and the released section carries every
      one of them.
- [ ] 1.3 Read the declared supply at the release head. Done when the reading
      reports no admissible move, names the releases held by the age (Mise
      2026.12.5 first among them), and is kept in the lane's evidence.
- [ ] 1.4 Run the predecessor fixture's admission locally against the published
      8.0.4 asset, as a change that sets a new `VERSION` requires. Done when
      `admitted_predecessor` from `tests.release.compatibility.fixtures` exits
      without assertion error, with the reading kept in the lane's evidence.

## 2. Verify the release record

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, Vale,
      codespell, Nox quality and `openspec validate --all --strict`. Done when
      each exits zero and `--prepare-release` accepts 8.0.5.
- [ ] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.5` to the accepted head and publish the tag to both
      Forges. Done when each Forge holds the tag and its tag run passes.
- [ ] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`.
