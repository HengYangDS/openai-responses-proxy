# Tasks

## 1. Provide the ETHOS Linux prerequisites only when missing

- [ ] 1.1 Define `#EthosRelease.#linuxProvide` in `.config/ci/graph/proof.cue` and use it in both
      peer models in place of the refresh and install commands. Done when
      `python -m tools.ci.project --write` regenerates `.github/workflows/verify.yml` and
      `.gitlab-ci.yml` and `python -m tools.ci.project` then reports no drift.
- [ ] 1.2 Test the command's control flow. Done when a test runs both peers' projected commands
      with stand-ins for `dpkg-query`, `apt-get` and `sudo`, under each peer's shell options, and
      asserts no apt call when all packages are present, a refresh and an install of exactly the
      missing packages otherwise, and a non-zero exit without an install when the refresh fails.
- [ ] 1.3 Prove the test can fail. Done when a temporary model that refreshes unconditionally makes
      the test fail, and the restored model passes.

## 2. Verify the change

- [ ] 2.1 Run `mise run quick` and the repository's governance and specification gates. Done when
      each exits 0.
- [ ] 2.2 Read one independent review of the change by a fresh session that has not seen it, and
      answer it. Done when every finding is answered in code or in `design.md` under "Review".
