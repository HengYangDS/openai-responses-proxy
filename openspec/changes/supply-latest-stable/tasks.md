## 1. Pins

- [x] 1.1 Move the seven Python pins in `pyproject.toml` and resolve `uv.lock` again with `--upgrade` under the release
      age (D1, D5). Done when `uv lock --check` passes and `uv.lock` contains only releases older than the age. uv
      0.13.10 moved the seven pins and six packages that only the lock pins.
- [x] 1.2 Move uv to 0.13.10 in the Mise declaration, uv's required version, the two GitLab uv images and
      `setup-uv` v10.4.0, each pinned by digest or commit (D2). Done when the projections render without drift. They
      differ only in these pins.
- [x] 1.3 Move CUE to 0.18.0 and format the CUE sources with it (D3). Done when `cue vet` passes and the tracked
      projections differ from the base only in the moved pins, or CUE stays at 0.17.1 with the reason recorded in D3.
      The job templates became hidden fields, and the two tests follow (D3).
- [x] 1.4 Move the Renovate image to 45.3.2 and the release image to the digest its tag names now (D2, D4). Done when
      `mise run dependencies:check` passes with the new image. It passed, and `dependencies:inspect` extracted every
      manager.
- [x] 1.5 Resolve `package-lock.json` and `mise.lock` again and record the move under `## [Unreleased]` in
      `CHANGELOG.md` (D5). Done when governance and the prose gate pass. Eighteen npm packages changed version, and npm
      reported no advisory.

## 2. Verification

- [x] 2.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves. All eleven packages passed on `c8fb21c5`; the pre-queue checks and the packages
      that the review's answers changed (`ci`, `forge`) pass again on the proved head.
- [x] 2.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer. Reviewed on 2026-11-29 at `c8fb21c5`; its two Important and eight Minor findings are answered in this
      Change's documents, `CHANGELOG.md` and the two tests.
- [x] 2.3 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes. Passed on
      `7a3c5c08`, ten gates, attestation `64ba5a95`.
