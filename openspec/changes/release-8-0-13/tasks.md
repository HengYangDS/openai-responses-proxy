# Tasks

## 1. Record the release

- [ ] 1.1 Open `## [8.0.13] - 2026-12-24` under an empty `## [Unreleased]` in `CHANGELOG.md`, stating what the
      Changes since 8.0.12 changed; set `VERSION` to 8.0.13. Done when `tools.release.metadata --prepare-release`
      accepts `VERSION` 8.0.13.
- [ ] 1.2 Take the reader's moves at the release head (D2). Done when `mise run supply` reports no move due.
- [ ] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the reading names the versions the tree
      holds and `tools.quality.supply check` exits zero.
- [ ] 1.4 Run the predecessor fixture's admission against the published 8.0.12 asset (D3). Done when it prints
      `admitted predecessor 8.0.12 < 8.0.13; executable present: True`, with `SHA256SUMS.sig` verified against the
      release-asset anchor.

## 2. Verify

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, `ruff format --check`,
      `openspec validate --all --strict`, and `mise run quick`. Done when each exits zero on the final planning
      head.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session that has not seen it, and answer
      every finding in code or in `design.md`. Done when every finding is answered.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.13` to the accepted head with `ethos land --release` and publish the tag to GitHub (D5). Done
      when GitHub holds the tag and its tag run passes.
- [ ] 3.2 Build the bundle from the tag run, create the GitHub Release with the `github` command, and read it back
      with `verify --json`. Done when it prints `"verified":true`.

The archive is a lifecycle step this file does not record as a task (CONTRIBUTING), and the release policy orders
the tag before the archive (D5).
