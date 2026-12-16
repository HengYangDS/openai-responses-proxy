# Tasks

## 1. Record the release

- [ ] 1.1 Set `VERSION` to 8.0.10. Done when the release metadata check,
      `tools.release.metadata --prepare-release`, accepts it.
- [ ] 1.2 Open `## [8.0.10] - 2026-12-16` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what `relay-hygiene-followup` changed and what the
      supply refresh moved.
- [ ] 1.3 Take the reader's moves at the release head (D2): `filelock` 4.6.1 and
      `pyyaml` 6.0.5 with uv's lock refreshed under its age, `prettier` 3.10.3
      with npm's lock, the Renovate image 45.35.2 by digest and `jdx/mise-action`
      5.6.1 by commit. Done when `mise run supply` reports no move due.
- [ ] 1.4 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds.
- [ ] 1.5 Run the predecessor fixture's admission against the published 8.0.9
      asset (D3). Done when `admitted_predecessor` admits it and its executable
      is present.

## 2. Verify

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`. Done when each exits
      zero.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding has an answer
      in code or in `design.md`.
- [ ] 2.3 Run `mise run check` under one host ticket on the head this record
      closes. Done when it exits zero with coverage above the policy floor.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.10` to the accepted head with `ethos land --release` and
      publish the tag to both Forges. Done when each Forge holds the tag and its
      tag run passes.
- [ ] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when it prints `"verified":true` with
      `"tree_equal":true`.
