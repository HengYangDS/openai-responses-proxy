# Tasks

## 1. Record the release

- [x] 1.1 Open `## [8.0.13] - 2026-12-24` under an empty `## [Unreleased]` in `CHANGELOG.md`, stating what the
      Changes since 8.0.12 changed; set `VERSION` to 8.0.13. Done when `tools.release.metadata --prepare-release`
      accepts `VERSION` 8.0.13. `tools.release.metadata --prepare-release` printed `release and governance metadata: 8.0.13 OK`.
- [x] 1.2 Take the reader's moves at the release head (D2). Done when `mise run supply` reports no move due. `uv lock --upgrade` moved `pygments` to 2.21.1; `npm update --package-lock-only` moved nothing; the reading of 2026-12-24T01:45:44Z reports 0 moves due, 7 held.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the reading names the versions the tree
      holds and `tools.quality.supply check` exits zero. 46 rows at 2026-12-24T01:45:44Z, and `check` exits zero.
- [x] 1.4 Run the predecessor fixture's admission against the published 8.0.12 asset (D3). Done when it prints
      `admitted predecessor 8.0.12 < 8.0.13; executable present: True`, with `SHA256SUMS.sig` verified against the
      release-asset anchor. Receipt `build/ethos/proxy-358ac825/predecessor-admission-8.0.13.txt`: `admitted predecessor 8.0.12 < 8.0.13; executable present: True`, and the local `SHA256SUMS` equals GitHub v8.0.12's (`291cbf21…`).

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, `ruff format --check`,
      `openspec validate --all --strict`, and `mise run quick`. Done when each exits zero on the final planning
      head. On `966367a3`'s tree: metadata OK; governance, ruff check and format, ty and Prettier exit 0; OpenSpec 10 passed; `mise run quick` 660 passed, 26 deselected, 7 subtests passed.
- [x] 2.2 Read one independent review of the whole Change by a fresh session that has not seen it, and answer
      every finding in code or in `design.md`. Done when every finding is answered. The reviewer read
      `61805c08..90ae6789` and found one Minor: the design's Context counted five Changes where six landed since the
      tag. Corrected here; nothing else was found, and the changelog entries, supply reading and mature pygments
      move were checked against the tree and the registries.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.13` to the accepted head with `ethos land --release` and publish the tag to GitHub (D5). Done
      when GitHub holds the tag and its tag run passes. The supply was re-read before this landing at
      2026-12-24T06:44:09Z: 0 moves due, 6 held; the due `cyclopts` 5.9.0 move was taken in `c075faf` and the reading
      rewritten at 2026-12-24T04:04:24Z. `ethos land --release --apply --authorize` on `c075faf` printed `pass
      released`; `v8.0.13` is signed annotated tag object `93596ad9` on `c075faf`; GitHub holds the tag and tag
      Verify run 51533306275 completed success.
- [x] 3.2 Build the bundle from the tag run, create the GitHub Release with the `github` command, and read it back
      with `verify --json`. Done when it prints `"verified":true`. `bundle` verified 6 files into
      `build/artifacts/8.0.13-c075faf6`; `github` created the Release (non-draft, non-prerelease, 6 assets);
      `verify --json` printed `"verified":true` with `github` in `forges` (`build/ethos/proxy-358ac825/verify-v8.0.13.json`).

The archive is a lifecycle step this file does not record as a task (CONTRIBUTING), and the release policy orders
the tag before the archive (D5).
