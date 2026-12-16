# Tasks

## 1. Record the release

- [x] 1.1 Open `## [8.0.11] - 2026-12-16` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what `remove-gitlab-forge` changed and what the
      supply refresh moved. Done when `tools.release.metadata --prepare-release`
      accepts `VERSION` 8.0.11 — `0bb5771b`; it printed
      `release and governance metadata: 8.0.11 OK`.
- [x] 1.2 Take the reader's moves at the release head (D2): the Renovate image
      by digest and `miseVersion` 2026.12.9 with the workflow projected. Done
      when `mise run supply` reports no move due — Renovate 45.37.0 and Mise
      2026.12.9 in `0bb5771b`, then Renovate 45.38.0 in the review's answer; the
      read of 2026-12-16T15:16:44Z reports 0 moves due and 6 held.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds — 46 rows at
      2026-12-16T15:17:24Z, and `tools.quality.supply check` exits zero.
- [x] 1.4 Run the predecessor fixture's admission against the published 8.0.10
      asset (D3). Done when `admitted_predecessor` admits it and its executable
      is present. It printed this line, with `SHA256SUMS.sig` verified against
      the release-asset anchor:
      `admitted predecessor 8.0.10 < 8.0.11; executable present: True`. The
      root's `build/ethos/proxy-358ac825/predecessor-admission-8.0.11.txt` holds
      it, and the two comparisons read at 2026-12-16T15:20:02Z: the anchor file
      equals the public trust variable, and the local `SHA256SUMS` equals the
      published v8.0.10 asset's.

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`. Done when each exits zero
      — on `0bb5771b`'s tree: `--prepare-release` OK; OpenSpec 10 passed;
      `nox -s governance` passed in 43 s; `dependencies:check` validated the
      config and `dependencies:inspect` exited 0 against the pulled 45.37.0
      image; `mise run quick` ran ruff, `ruff format --check`, ty and the
      repository's quality tools and passed 645 tests in 66 s. The review's
      answer reran `governance` and both dependency gates against the pulled
      45.38.0 image.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding has an answer
      in code or in `design.md`. The review of `aaf5feb5` returned
      `changes-required` with seven findings; `design.md`'s "The independent
      review" answers each.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.11` to the accepted head with `ethos land --release` and
      publish the tag to GitHub (D5, D6). Done when GitHub holds the tag and its
      tag run passes. `v8.0.11` is the signed annotated tag object `5b2e4cdc` on
      `82c6bf72`; GitHub reads back the same object, and tag run 49842454876
      passed on its second attempt after the first found no macOS runner.
- [x] 3.2 Build the bundle from the tag run, create the GitHub Release with the
      `github` command, and read it back with `verify --json`. Done when it
      prints `"verified":true`. `bundle` verified 6 files, `github` created
      Release 485133738, and `verify --json` printed `"verified":true` with
      `"signature_verified":true`.
