# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.5. Done when `VERSION` names it. `VERSION` reads 8.0.5 at `f2071343`.
- [x] 1.2 Move the Unreleased entries under `## [8.0.5] - 2026-12-08`. Done when
      `## [Unreleased]` holds no entry and the released section carries every
      one of them. `## [Unreleased]` is empty and `## [8.0.5] - 2026-12-08`
      carries both Changed entries and the Fixed entry at `f2071343`.
- [x] 1.3 Read the declared supply at the release head. Done when the reading
      reports no admissible move, names the releases held by the age (Mise
      2026.12.5 first among them), and is kept in the lane's evidence. The
      first reading admitted Renovate 45.17.1 and the release took it at
      `aff64456`; the final reading
      `build/ethos/proxy-864c4964/supply-read-20261208-final.json` (read
      2026-12-08T04:34:42Z) reports 0 moves and 4 held, Mise 2026.12.5 and
      Renovate 45.20.3 among them.
- [x] 1.4 Run the predecessor fixture's admission locally against the published
      8.0.4 asset, as a change that sets a new `VERSION` requires. Done when
      `admitted_predecessor` from `tests.release.compatibility.fixtures` exits
      without assertion error, with the reading kept in the lane's evidence. It
      admitted 8.0.4's macOS asset against its signed checksums and the trust
      anchor file `build/ethos/proxy-864c4964/release-asset-trust.txt`
      (sha256 `b30c0749…`, the bytes of the repository variable
      `OPENAI_RESPONSES_PROXY_RELEASE_ASSET_TRUST`); the 8.0.4 macOS archive
      hashes to `89f9b069…` and its `SHA256SUMS.sig` verified against that
      anchor; version order 8.0.4 < 8.0.5, executable present
      (`build/ethos/proxy-864c4964/predecessor-admission.txt`).

## 2. Verify the release record

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, Nox
      quality, `openspec validate --all --strict`, and the dependency-policy
      gates the pin move triggers (`mise run dependencies:check` and
      `mise run dependencies:inspect`). Done when each exits zero and
      `--prepare-release` accepts 8.0.5. On `aff64456`: `--prepare-release`
      "8.0.5 OK"; `openspec validate` 10 of 10; governance successful in 41
      seconds; quality successful in 6 seconds under one host ticket; both
      dependency tasks exit zero offline against the pulled 45.17.1 image
      (`build/ethos/proxy-864c4964/dependencies-45171.txt`).
- [x] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered. A fresh review session at `a9c93028` returned pass
      with two Important and four Minor findings; all six are answered in
      `a9c93028`: the dependency-policy gates run and are kept in
      `build/ethos/proxy-864c4964/dependencies-45171.txt`, D2's workflow
      sentence is corrected, the trust file and digests are named, the
      `fast-wrap-ansi` count is split, and the four held releases are named.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.5` to the accepted head and publish the tag to both
      Forges. Done when each Forge holds the tag and its tag run passes.
      `v8.0.5` is the signed annotated tag `95ea1f06` on `049efd61`, on both
      Forges; GitHub's tag Verify run 48008683327 passed and GitLab's tag
      pipeline 21985 passed.
- [x] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`. `bundle` verified six files; `both` created both
      Releases from that one bundle through the host's `glab` login; `verify`
      printed `"verified":true` and `"tree_equal":true`, both Forges listing
      the same six asset digests and tag object `95ea1f06`, signatures
      verified on both.
