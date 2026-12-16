# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.10. Done when the release metadata check,
      `tools.release.metadata --prepare-release`, accepts it — `0d3e83b4`; it
      printed `release and governance metadata: 8.0.10 OK`.
- [x] 1.2 Open `## [8.0.10] - 2026-12-16` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what `relay-hygiene-followup` changed and what the
      supply refresh moved — `0d3e83b4`.
- [x] 1.3 Take the reader's moves at the release head (D2): `filelock` 4.6.1 and
      `pyyaml` 6.0.5 with uv's lock refreshed under its age, `prettier` 3.10.3
      with npm's lock, the Renovate image 45.35.2 by digest and `jdx/mise-action`
      5.6.1 by commit. Done when `mise run supply` reports no move due —
      `0d3e83b4`; the read of 2026-12-16T01:51:55Z reports 0 moves due and 3 held.
- [x] 1.4 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds — 48 rows at
      2026-12-16T01:51:22Z in `0d3e83b4`.
- [x] 1.5 Run the predecessor fixture's admission against the published 8.0.9
      asset (D3). Done when `admitted_predecessor` admits it and its executable
      is present — it printed `admitted predecessor 8.0.9 < 8.0.10; executable
present: True`, with `SHA256SUMS.sig` verified against the release-asset
      anchor and the local `SHA256SUMS` equal to the published v8.0.9 asset's
      digest; the reading is in the root's
      `build/ethos/proxy-358ac825/predecessor-admission-8.0.10.txt`.

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`. Done when each exits
      zero — on `0d3e83b4`'s tree: `--prepare-release` OK; OpenSpec 10 passed;
      `dependencies:check` validated the config and `dependencies:inspect`
      exited 0 against the pulled 45.35.2 image; `mise run quick` ran ruff,
      `ruff format --check`, ty and the repository's quality tools and passed
      653 tests in 34 s. Governance then refused `7554f096` with projection drift
      in `.github/workflows/verify.yml`, which `toolchains.cue` projects;
      `8d428c84` regenerated it with `tools.ci.project --write`, and on that head
      governance and `workflow-check` both exit 0.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding has an answer
      in code or in `design.md`. The review returned `changes-required` with five
      findings; `review-forward-fix-8-0-10` answered 2, 4 and 5 in code and tests
      and merged here at `ccc81a7f`, and this head answers 1 and 3: the Changelog
      no longer states the catalog refusal, and `design.md` records the review
      with finding 3's spec sentence.
- [x] 2.3 Run `mise run check` under one host ticket on the head this record
      closes. Done when it exits zero with coverage above the policy floor.
      Ticket 01797401327312230000-48151 queued 14:08:46, admitted 14:12:02,
      released 14:19:13 on `1139e455`: tests-3.14 and coverage each passed 3180
      with 5 skipped and 112 deselected, TOTAL 97.44%, and `dependencies:check`
      exited zero.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.10` to the accepted head with `ethos land --release` and
      publish the tag to both Forges. Done when each Forge holds the tag and its
      tag run passes. Bound to the accepted head after the archive, as 8.0.9's.
- [x] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when it prints `"verified":true` with
      `"tree_equal":true`. Created from the release head after the tag, as
      8.0.9's.
