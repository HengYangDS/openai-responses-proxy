# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.8. Done when `VERSION` names it and `tools.release.metadata --prepare-release`
      accepts the tag that names it. `VERSION` reads 8.0.8 and `--prepare-release` printed
      `release and governance metadata: 8.0.8 OK`.
- [x] 1.2 Record 8.0.8 in `CHANGELOG.md` under `## [8.0.8] - 2026-12-13`. Done when `## [Unreleased]` holds no entry
      and the released section states what the six Changes changed and what the supply refresh moved. `[Unreleased]`
      is empty; the section carries four `Changed` entries: the ETHOS 0.2.0-beta.15 move with the corrected record,
      the supply refresh, the one-step ETHOS prerequisites and the bounded liveness rule.
- [x] 1.3 Read the declared supply at the release head and take its admissible moves. Done when the reading kept in
      `docs/evidence/supply-reading.json` reports no move due and `mise run supply` exits 0. The read at
      2026-12-13T13:00:45Z named two moves — `uv` 0.13.14→0.13.15 and the Renovate image 45.30.2→45.30.3 — and
      Renovate 45.30.4 crossed the age while 45.30.3 was being applied, so the newest past-age release is taken.
      Applied: `uv` 0.13.15 at `[tools] uv`, `required-version` and the GitLab uv image
      (`0.13.15-python3.14-trixie-slim`, digest `7e6ab7c5…`), which the quality tests require to agree with the pin;
      Renovate 45.30.4 by digest `c0de10c7…`. The reading written at 13:31:56Z reports 0 moves due and 5 held
      (filelock 4.5.3, OpenSpec 2.4.1, Renovate 45.32.2, mise 2026.12.7, ETHOS by its own rule), and
      `mise run supply` exited 0 at 13:32:30Z. The two reads are kept in the root repository's
      `build/ethos/proxy-358ac825/` as `supply-read-13-00-45.log` and `supply-read-13-32-30.log`.
- [x] 1.4 Run the predecessor fixture's admission locally against the published 8.0.7 asset, as a change that sets a
      new `VERSION` requires. Done when `admitted_predecessor` runs under pytest without assertion error and its
      reading is kept. It admitted 8.0.7 < 8.0.8 with the executable present, after `ssh-keygen -Y verify` accepted
      the release's `SHA256SUMS.sig` against the release-asset anchor; the reading is in the root repository's
      `build/ethos/proxy-358ac825/predecessor-admission.txt`.

## 2. Verify the release record

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, the Nox quality session,
      `openspec validate --all --strict`, and the dependency-policy gates the pin moves trigger
      (`mise run dependencies:check`, `mise run dependencies:inspect`). Done when each exits zero and
      `--prepare-release` accepts 8.0.8. On `3e85205c`: `--prepare-release` OK; governance rc 0; the lane's ruff
      "All checks passed!" for check and format; `openspec validate --all --strict` 10 passed, 0 failed;
      `dependencies:check` and `dependencies:inspect` rc 0 offline against the pulled 45.30.4 image; `mise run quick`
      successful (651 passed, 7 subtests, 50 s); the check under one host ticket (70472): tests 3169 passed, 5
      skipped, 112 deselected in 207.71 s, coverage session successful, `dependencies:check` rc 0. Re-run on
      `d6773dcf`, the head that answers the review: governance rc 0, ruff check and format clean,
      `openspec validate --all --strict` 10 passed, `mise run quick` rc 0 in 68.62 s.
- [x] 2.2 Read one independent review of the Change. Done when every Important finding is answered in `design.md`
      under "Review" and, where it changes the record, in the documents it names. A fresh agent that had not seen
      the Change read it at `ea1b5989` and returned two Important, three Minor and two Nit. Both Important findings
      changed the record: the changelog now names the payload's runtime move and splits the holds by cause (the age
      holds filelock, OpenSpec and Renovate; mise waits on the GitLab runner at 2026.12.5). The Minor findings fixed
      the `required-version` file, the declared-age source and the two-step Renovate move; the Nits kept the two
      supply logs as evidence and re-ran the gates on `d6773dcf`.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.8` to the accepted head and publish the tag to both Forges. Done when each Forge holds the tag
      and its tag run passes. `ethos land --release` created the signed annotated tag object `e061880f` on
      `120d8f6b`; `ethos publish --ref refs/tags/v8.0.8` published it to both Forges, which each read back
      `e061880f` peeling to `120d8f6b`. GitHub tag `Verify` run 49130335257 passed and GitLab tag pipeline 23766
      passed.
- [x] 3.2 Build the bundle from the release head, create both Releases with `both --gitlab-credential-kind glab`,
      and read them back with `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`. `bundle` verified 6 files into `build/artifacts/8.0.8-120d8f6b`; `both` created
      GitHub's Release and then GitLab's from that one bundle; `verify --json` printed `"verified":true`,
      `"tree_equal":true` and `"assets_equal":true` for tag `v8.0.8` (`build/ethos/proxy-358ac825/verify-v8.0.8.json`).
      The GitLab git evidence reads the tag over the project's SSH URL: the publisher's hardened environment
      carries no Git credentials, so the HTTP URL cannot fetch without a prompt while the SSH URL authenticates
      from the agent.
