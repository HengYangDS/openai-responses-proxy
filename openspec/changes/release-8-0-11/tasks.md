# Tasks

## 1. Record the release

- [ ] 1.1 Open `## [8.0.11] - 2026-12-16` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what `remove-gitlab-forge` changed and what the
      supply refresh moved. Done when `tools.release.metadata --prepare-release`
      accepts `VERSION` 8.0.11.
- [ ] 1.2 Take the reader's moves at the release head (D2): the Renovate image
      45.37.0 by digest and `miseVersion` 2026.12.9 with the workflow projected.
      Done when `mise run supply` reports no move due.
- [ ] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds.
- [ ] 1.4 Run the predecessor fixture's admission against the published 8.0.10
      asset (D3). Done when `admitted_predecessor` admits it and its executable
      is present.

## 2. Verify

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`. Done when each exits zero.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding has an answer
      in code or in `design.md`.
- [ ] 2.3 Run `mise run check` under one host ticket on the head this record
      closes. Done when it exits zero with coverage above the policy floor.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.11` to the accepted head with `ethos land --release` and
      publish the tag to GitHub (D5). Done when GitHub holds the tag and its tag
      run passes.
- [ ] 3.2 Build the bundle from the tag run, create the GitHub Release with the
      `github` command, and read it back with `verify --json`. Done when it
      prints `"verified":true`.
