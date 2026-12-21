# Tasks

## 1. Record the release

- [x] 1.1 Open `## [8.0.12] - 2026-12-21` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what the thirteen Changes since 8.0.11 changed and
      what the supply refresh held; set `VERSION` to 8.0.12. Done when
      `tools.release.metadata --prepare-release` accepts `VERSION` 8.0.12.
- [x] 1.2 Take the reader's moves at the release head (D2). Done when
      `mise run supply` reports no move due and the locks moved nothing.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds and `tools.quality.supply check`
      exits zero.
- [x] 1.4 Run the predecessor fixture's admission against the published 8.0.11
      asset (D3). Done when it prints `admitted predecessor 8.0.11 < 8.0.12;
executable present: True` and the two anchor comparisons are recorded.

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, `nox -s governance`,
      `ruff format --check`, `openspec validate --all --strict`, and
      `mise run quick`. Done when each exits zero.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in code or in `design.md`.
      Done when the reviewer reports no unresolved finding.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.12` to the accepted head with `ethos land --release` and
      publish the tag to GitHub (D5, D6). Done when GitHub holds the tag and its
      tag run passes.
- [ ] 3.2 Build the bundle from the tag run, create the GitHub Release with the
      `github` command, and read it back with `verify --json`. Done when it
      prints `"verified":true`.

The archive is a lifecycle step this file does not record as a task
(CONTRIBUTING, "A source-only Change closes in one order").
