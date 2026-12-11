# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.6. Done when `VERSION` names it and `tools.release.metadata --prepare-release`
      accepts the tag that names it. `VERSION` reads 8.0.6 and `--prepare-release` printed
      `release and governance metadata: 8.0.6 OK`.
- [x] 1.2 Move the Unreleased entries under `## [8.0.6] - 2026-12-11`. Done when `## [Unreleased]` holds no entry
      and the released section carries every one of them. `## [Unreleased]` is empty and `## [8.0.6] - 2026-12-11`
      carries every entry the section held.
- [x] 1.3 Read the declared supply at the release head and take its admissible moves. Done when the reading kept in
      `docs/evidence/supply-reading.json` reports no move due, the `uv` row keeps `current` 0.13.14 against
      `admitted` 0.13.13, and `mise run supply` exits 0. The release took filelock 4.4.1 to 4.4.2, Renovate 45.25.2
      to 45.25.3 at `sha256:46f9ee69…`, and virtualenv 21.17.1 to 21.17.2 in `uv.lock`; the reading
      (2026-12-11T06:15:03Z) reports 48 rows, 0 moves and 8 held, `uv` among them with `current` 0.13.14 against
      `admitted` 0.13.13, and `mise run supply` exits 0.
- [x] 1.4 Run the predecessor fixture's admission locally against the published 8.0.5 asset, as a change that sets a
      new `VERSION` requires. Done when `admitted_predecessor` from `tests.release.compatibility.fixtures` exits
      without assertion error and the reading is kept in the lane's evidence. It printed
      `admitted 8.0.5 < 8.0.6: executable present True`; the trust anchor (sha256 `b30c0749…`) verified 8.0.5's
      `SHA256SUMS.sig` and the archive hashes to `2d88844a…` (`build/ethos/proxy-864c4964/predecessor-admission.txt`).

## 2. Verify the release record

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, the Nox quality session,
      `openspec validate --all --strict`, and the dependency-policy gates the pin moves trigger
      (`mise run dependencies:check`, `mise run dependencies:inspect`). Done when each exits zero and
      `--prepare-release` accepts 8.0.6. `--prepare-release`: `8.0.6 OK`; `openspec validate --all --strict`: 10
      passed, 0 failed; governance successful in 29 s; `mise run quick` 646 passed; both dependency tasks exit zero
      offline against the pulled 45.25.3 image. All five ran again at the review head and their output is kept in
      `build/ethos/proxy-864c4964/release-2-1-20261211.txt`.
- [x] 2.2 Read one independent review of the Change. Done when every Important finding is answered. A fresh agent
      that had not seen the Change reviewed `173e0d89..05f2ec79` and the Change directory and returned "changes
      needed": two Important, one Minor, one Nit. Both Important findings are answered in `proposal.md` and D4 (the
      payload delta is six files under `lifecycle/` plus `pyproject.toml`, and only GitHub's tag pipeline assembles
      and signs the bundle); the Minor is closed by re-running 2.1's gates; the Nit is deferred to a successor
      Change. The answers are listed in `design.md` under "Review".

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.6` to the accepted head and publish the tag to both Forges. Done when each Forge holds the tag
      and its tag run passes. `ethos land --release` released the signed annotated tag object `0096106a` on
      `cd736e2e` and `ethos publish --ref refs/tags/v8.0.6` published it to both Forges (receipt `2547ccf0…`); both
      read back `0096106a`. GitHub tag `Verify` run 48773278324 passed at 19:38:44 CST and GitLab tag pipeline 23185
      passed at 19:28:33 CST with both jobs success.
- [x] 3.2 Build the bundle from the release head, create both Releases with `both --gitlab-credential-kind glab`,
      and read them back with `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`. `bundle` verified 6 files into `build/artifacts/8.0.6-cd736e2e`; `both` created GitHub's
      Release and then matched both; `verify --json` printed `"verified":true`, `"tree_equal":true` and
      `"assets_equal":true` with `github` and `gitlab` in `forges` (`build/ethos/proxy-358ac825/verify-v8.0.6.json`).
      Two traps the attempts proved: `--gitlab-api-base` must carry `/api/v4` (without it a 302 to the sign-in page
      makes the CI evidence read as malformed), and GitHub's `publish` requires a new or empty `--workspace`.
