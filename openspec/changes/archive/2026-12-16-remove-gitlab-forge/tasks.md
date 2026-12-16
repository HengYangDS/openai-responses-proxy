# Tasks

## 1. Verification works on the declared peers

- [x] 1.1 `tests/release/publication/test_proof.py` covers one peer reporting
      `verified` true, an empty peer set refused as `publication_peers_absent`,
      and two peers differing on one payload reporting `peer_payloads_differ`
      with `verified` false.
- [x] 1.2 `evaluator.evaluate(tag, forges)` accepts one or more peers, requires at
      least one, drops the five cross-peer equality fields, records
      `peer_payloads_differ` only when more than one peer is present, and returns
      `schema_version: 2`; 1.1's tests pass.
- [x] 1.3 `verification.verify` takes one declared peer's inputs, `--git-url`,
      `--repository` and `--anchor`; its tests cover GitHub-only success and the
      GitHub verification failure reasons.

## 2. One publication peer

- [x] 2.1 `ethos status --json` and the release tooling read a
      `.ethos/release.toml` that declares GitHub alone; `evaluator` and
      `verification` tests pass against it.
- [x] 2.2 `tools/release/publication/gitlab/` and its tests are deleted, the
      `gitlab` and `both` commands are gone from `__main__.py`, `git.collect`
      admits GitHub alone, and the GitLab credential helpers are removed;
      `python -m tools.release.publication --help` lists `bundle`, `github`,
      `predecessor` and `verify`.

## 3. The GitLab CI projection leaves

- [x] 3.1 `.gitlab-ci.yml` and `.config/ci/peers/gitlab/` are deleted, together
      with their runner entry, retained step, digest entry and platform runner
      tags; `tools/ci/project.py` no longer projects them.
- [x] 3.2 `#Toolchains.miseVersion` is a declared literal, now 2026.12.8, which
      the supply reading admits; `tools/quality/supply.py` reads that literal and
      `python -m tools.quality.supply check` passes with the guest reader gone.
- [x] 3.3 `tools/quality/governance.py` runs gitleaks for GitHub;
      `tools/release/metadata.py` drops its `.gitlab-ci.yml` assertions and
      required GitLab files while keeping the checks `.github/workflows/verify.yml`
      still runs; the governance, supply and metadata tests pass.

## 4. Release 8.0.11 and the 8.0.10 read-back

- [x] 4.1 `VERSION` is 8.0.11 and the Changelog records the removal under
      `[Unreleased]`; the version and Changelog tests pass.
- [x] 4.2 One independent read-only review of the whole Change is answered in
      code or in `design.md`. Done: a review that had not seen the Change
      returned sixteen findings, and commit `544974f2` plus `design.md`'s
      "Independent review" answer every one. The full proof of the archived
      head is the land gate; its Attestation goes to the pull request and the
      ledger rather than to a task here, because a task ticked after the proof
      would itself be a head the proof does not cover.
- [x] 4.3 `python -m tools.release.publication verify --tag v8.0.10` reports
      `verified` true on the already-published GitHub release, proving the
      read-back this Change owes. Evidence: `verified: true`,
      `signature_verified: true`, release `484421210`, CI `49743497662`
      success on `976d479f`.
