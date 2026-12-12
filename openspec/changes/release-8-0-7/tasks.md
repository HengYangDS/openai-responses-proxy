# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.7. Done when `VERSION` names it and `tools.release.metadata --prepare-release`
      accepts the tag that names it. `VERSION` reads 8.0.7 and `--prepare-release` printed
      `release and governance metadata: 8.0.7 OK` at 2026-12-12T00:00:00Z; the check refuses a heading dated after
      the current UTC day, so the 2026-12-12 heading was read after midnight UTC.
- [x] 1.2 Record 8.0.7 in `CHANGELOG.md` under `## [8.0.7] - 2026-12-12`. Done when `## [Unreleased]` holds no entry
      and the released section states what the publication-input Change fixed and what the supply refresh moved.
      `## [Unreleased]` is empty; the section carries one `Fixed` entry and one `Changed` entry whose times match the
      recorded reading.
- [x] 1.3 Read the declared supply at the release head and take its admissible moves. Done when the reading kept in
      `docs/evidence/supply-reading.json` reports no move due and `mise run supply` exits 0. Three reads named the
      moves: five at 2026-12-11T23:34:06Z (`cyclopts` 5.7.3→5.7.4, ruff 0.17.6→0.17.7, ty 1.3.0→1.4.0, Renovate
      45.25.3→45.28.4, three `uv.lock` entries), `filelock` 4.4.2→4.5.0 at 23:48:31Z, and none at 23:49:40Z. Six moves
      are applied: those five plus `filelock`, with the image pin at 45.28.5, which crossed the age 46 s after the
      first read; the three `uv.lock` entries are argcomplete 3.8.0→3.9.1, distlib 0.4.4→0.4.5 and virtualenv
      21.17.2→21.17.3. The recorded reading reports 48 rows, 0 moves and 6 held.
- [x] 1.4 Run the predecessor fixture's admission locally against the published 8.0.6 asset, as a change that sets a
      new `VERSION` requires. Done when `admitted_predecessor`
      (`tests/release/compatibility/fixtures.py:81`) runs under pytest without assertion error and its reading is
      kept. The run admitted 8.0.6 < 8.0.7 with the executable present, and the trust anchor (sha256 `b30c0749…`)
      verified 8.0.6's `SHA256SUMS.sig`; the reading is in the root repository's
      `build/ethos/proxy-358ac825/predecessor-admission.txt`.

## 2. Verify the release record

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, the Nox quality session,
      `openspec validate --all --strict`, and the dependency-policy gates the pin moves trigger
      (`mise run dependencies:check`, `mise run dependencies:inspect`). Done when each exits zero and
      `--prepare-release` accepts 8.0.7. Re-run at the answered head `28738933`, each reading kept in
      `build/ethos/proxy-358ac825/`: `--prepare-release` printed `release and governance metadata: 8.0.7 OK`
      (00:52:21Z, `prepare-release-28738933.log`); `openspec validate --all --strict` reported 10 passed, 0 failed
      (00:52:22Z, `openspec-validate-28738933.log`); `nox -s governance` was successful in 27 s (00:52:50Z,
      `governance-28738933.log`); both dependency tasks exit 0 offline against the pulled 45.28.5 image (00:52:51Z
      `dependencies-check-28738933.log`, 00:52:54Z `dependencies-inspect-28738933.log`); `mise run quick` reported
      646 passed, 26 deselected, 7 subtests in 38 s (released 00:55:10Z, `quick-28738933.log`). The first quick run
      failed on ty 1.4.0's `unsound-return` at `tools/quality/supply_sources.py:113`; the repair at `c5ad841`
      passed every gate.
- [x] 2.2 Read one independent review of the Change. Done when every Important finding is answered in `design.md`
      under "Review" and, where it changes the record, in the documents it names. A fresh agent session that had not
      seen the Change read it at `ae504be1` and returned 4 Important, 5 Minor and 3 Nit. The answers are in
      `design.md` "Review" and in `CHANGELOG.md`, `proposal.md` and tasks 1.2–1.4, committed at `28738933`; one Nit
      (the supplied reading's absolute `root` field) is deferred deliberately and recorded there as open.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.7` to the accepted head and publish the tag to both Forges. Done when each Forge holds the tag
      and its tag run passes. `ethos land --release --apply --authorize` released the signed annotated tag object
      `d3d4f48b` on `04985d3d`, and `ethos publish --ref refs/tags/v8.0.7` published it to both Forges; both read
      back `d3d4f48b`. GitHub tag `Verify` run 48914915396 passed, and GitLab tag pipeline 23306 passed with its two
      jobs success.
- [x] 3.2 Build the bundle from the release head, create both Releases with `both --gitlab-credential-kind glab`,
      and read them back with `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`. `bundle` verified 6 files into `build/artifacts/8.0.7-04985d3d`; `both` created GitHub's
      Release and then GitLab's from that one bundle; `verify --json` printed `"verified":true`, `"tree_equal":true`
      and `"assets_equal":true` for tag `v8.0.7` (`build/ethos/proxy-358ac825/verify-v8.0.7.json`). `--gitlab-api-base`
      carried `/api/v4`, and GitHub's publish took a fresh `--workspace`, the two traps 8.0.6 recorded.
