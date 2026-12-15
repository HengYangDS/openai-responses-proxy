# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.9. Done when `tools.release.metadata
--prepare-release` accepts it — `5ec5fb66`; it printed
      `release and governance metadata: 8.0.9 OK`.
- [x] 1.2 Open `## [8.0.9] - 2026-12-15` under an empty `## [Unreleased]` in
      `CHANGELOG.md`, stating what the three archived Changes changed and what
      the supply refresh moved — `5ec5fb66`; the metadata check requires the
      `Unreleased` heading to stay.
- [x] 1.3 Take the reader's two moves at the release head (D1): `cyclopts` 5.7.6
      with uv's lock refreshed, and the Renovate image 45.32.4 by digest. Done
      when `mise run supply` reports no move for either — `5ec5fb66`; the read of
      2026-12-15T01:03:35Z reports 0 moves due and 7 held.
- [x] 1.4 Move the `cpython-3.14.11` build to 20261211 in `mise.lock` through
      `mise lock` (D2). Done when every declared platform names the new build
      with a checksum and `mise run bootstrap` succeeds — `5ec5fb66`; all five
      declared platforms carry 20261211 and bootstrap exited 0.
- [x] 1.5 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds — 48 rows at
      2026-12-15T01:03:02Z in `6efb8cb7`.
- [x] 1.6 Run the predecessor fixture's admission against the published 8.0.8
      asset (D3). Done when `admitted_predecessor` admits it and its executable
      is present — it printed `admitted predecessor 8.0.8 < 8.0.9; executable
present: True`, with `SHA256SUMS.sig` verified against the release-asset
      anchor; the reading is in the root's
      `build/ethos/proxy-358ac825/predecessor-admission.txt`.

## 2. Verify

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`. Done when each exits
      zero — on the answering head: `--prepare-release` OK; governance rc 0;
      ruff (the repository config) passed its check and its format check;
      OpenSpec 10 passed; `dependencies:check` validated the config and
      `dependencies:inspect` finished in 455 ms against the pulled 45.32.4
      image; `mise run quick` passed in 50 s.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it — it returned `changes-required` with
      two Important, one Minor and one Nit, all answered in `f291efc9` and in
      `design.md` under "Review".
- [x] 2.3 Run `mise run check` under one host ticket on the head this record
      closes, then archive and prove the archive head — check ticket 2312 on
      `3fdb50e7`: queued 09:56:06, admitted 09:56:07, released 10:02:34, rc=0;
      3169 passed, 5 skipped, 112 deselected in 186.44 s, branch coverage
      94.15%. The archive and proof follow on this head's archive commit.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.9` to the accepted head with `ethos land --release` and
      publish the tag to both Forges. Done when each Forge holds the tag and its
      tag run passes. Bound to the accepted head after the archive, as 8.0.8's.
- [x] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when it prints `"verified":true` with
      `"tree_equal":true`. Created from the release head after the tag, as 8.0.8's.
