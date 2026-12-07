# Tasks

## 1. Record the release

- [x] 1.1 Set `VERSION` to 8.0.4. Done when `VERSION` names it.
- [x] 1.2 Move the Unreleased entries under `## [8.0.4] - 2026-12-07`. Done when
      `## [Unreleased]` holds no entry and the released section carries both fixes.
- [x] 1.3 Move every declared pin to its newest stable release past the 24-hour
      and 30-minute age. Done when a reading from the declarations reports no
      admissible move, and the Changelog names every release younger than the age
      and says which pin moved. Evidence: reading
      `build/ethos/proxy-864c4964/supply-read-20261207.json`, read at
      2026-12-07T03:12:12Z over 46 pins; Renovate 45.16.0 moved, 45.16.1 through
      45.17.1 are younger than the age.
- [x] 1.4 Run the predecessor fixture's admission locally against the published
      8.0.3 asset, as a change that sets a new `VERSION` requires. Done when
      `admitted_predecessor` from `tests.release.compatibility.fixtures` exits
      without assertion error, with the reading kept in the lane's evidence. It
      admitted 8.0.3's macOS asset against its signed checksums and the asset trust
      anchor for current 8.0.4
      (`build/ethos/proxy-864c4964/predecessor-admission.txt`). The handoff journey
      registers a host service, so it runs in the hosted release compatibility
      jobs on the tag.

## 2. Verify the release record

- [x] 2.1 Run `tools.release.metadata --prepare-release`, governance, Vale,
      codespell, Nox quality and `openspec validate --all --strict`. Done when each
      exits zero and `--prepare-release` accepts 8.0.4. Evidence at `eaa18f7e`:
      8.0.4 OK, each gate `rc=0`, and 10 of 10 validated; the commit after it
      changes only this checklist.
- [x] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered. It found two Important, answered in `eaa18f7e`: the
      supply sentence named only the newest release younger than the age (the
      Changelog, the design and 1.3 now name every one, and the reading is kept),
      and the predecessor admission was missing (1.4, run). Its four Minor
      findings are answered too: the repairs live in `tools/` and ship in no
      payload, the reading's fifth file is named, the ETHOS pre-release pin is
      left to its own rule, and the environment-token refusal is in the
      Changelog.

## 3. Publish and verify

- [x] 3.1 Bind `v8.0.4` to the accepted head and publish it to both Forges. Done
      when each Forge holds the tag and its tag run passes. `v8.0.4` is the signed
      annotated tag `64acc649` on `bfae6e92`, on both Forges; GitHub's tag Verify
      run passed and GitLab's tag pipeline 21622 passed.
- [x] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when `verify` prints `"verified":true` with
      `"tree_equal":true`. `bundle` verified six files; `both` created both
      Releases from that one bundle through the host's `glab` login; `verify`
      printed `"verified":true` and `"tree_equal":true`, both Forges listing the
      same six asset digests.
