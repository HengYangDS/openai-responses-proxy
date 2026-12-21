# Tasks

## 1. Record the release

- [x] 1.1 Open `## [8.0.12] - 2026-12-21` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what the thirteen Changes since 8.0.11 changed and
      what the supply refresh held; set `VERSION` to 8.0.12. Done when
      `tools.release.metadata --prepare-release` accepts `VERSION` 8.0.12 — it
      printed `release and governance metadata: 8.0.12 OK` in `06b6907f`.
- [x] 1.2 Take the reader's moves at the release head (D2). Done when
      `mise run supply` reports no move due and the locks moved nothing — the
      reading of 2026-12-21T01:00:50Z reports 0 moves due and 7 held (6 by the
      `[hold]` table), and the two lock refreshes moved no entry.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds and `tools.quality.supply check`
      exits zero — 46 rows at 2026-12-21T01:00:50Z, and `check` exits zero.
- [x] 1.4 Run the predecessor fixture's admission against the published 8.0.11
      asset (D3). Done when it prints this line, with `SHA256SUMS.sig`
      verified against the release-asset anchor:
      `admitted predecessor 8.0.11 < 8.0.12; executable present: True`. The
      root's `build/ethos/proxy-358ac825/predecessor-admission-8.0.12.txt` holds
      it, read at 2026-12-21T01:07:16Z: the anchor file equals the public trust
      variable, and the local `SHA256SUMS` equals the published v8.0.11
      asset's.

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, `nox -s governance`,
      `ruff format --check`, `openspec validate --all --strict`, and
      `mise run quick`. Done when each exits zero — on `06b6907f`'s tree:
      `--prepare-release` OK; governance passed in 26 s; ruff format under
      `.config/checks/ruff/ruff.toml` reported 364 files formatted; OpenSpec 10
      passed; `mise run quick` passed 652 tests in 35.41 s.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in code or in `design.md`.
      Done when the reviewer reports no unresolved finding — the fresh reviewer
      at `49e52c44` returned `change-required` with eleven findings (four
      Important, seven Minor); the answers are in `design.md` and the tree, and
      on `de83e00b` the same reviewer returned `approve-with-minor` (nine
      resolved, finding 10 answered with the `relay/sse.py:399` evidence, three
      wording corrections in `0ba3529c`).

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.12` to the accepted head with `ethos land --release` and
      publish the tag to GitHub (D5, D6). Done when GitHub holds the tag and its
      tag run passes. `v8.0.12` is the signed annotated tag object `10938de5` on
      `d5d4b6bd`; GitHub reads back the same object, and tag run 50721833244
      completed success. The supply was re-read before this landing at
      2026-12-21T03:47:17Z: 0 moves due, 7 held, 46 rows (D4).
- [x] 3.2 Build the bundle from the tag run, create the GitHub Release with the
      `github` command, and read it back with `verify --json`. Done when it
      prints `"verified":true`. `bundle` verified 6 files in
      `build/artifacts/8.0.12-d5d4b6bd`, `github` created Release 490673635 with
      6 assets, and `verify --json` printed `"verified":true` with
      `"signature_verified":true` (root
      `build/ethos/proxy-358ac825/verify-v8.0.12.json`).

The archive is a lifecycle step this file does not record as a task: a Change
never records its own archive, landing or lane retirement as a completed task
(CONTRIBUTING), and the release policy orders the tag before the archive (D6).
