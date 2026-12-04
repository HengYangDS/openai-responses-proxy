## 1. ETHOS

- [x] 1.1 Select 0.2.0-beta.13 in this lane with its `ethos hook install --runtime`, write the pin with
      `ethos lane repair-paradigm --pin` and lock it with `mise lock github:HengYangDS/ethos` (D1). Done when the lock
      changes only in ETHOS's entries and `ethos status` in the lane reports the pinned release. In `53795dd0` the pin
      line changed alone and the lock changed in ETHOS's five entries, whose checksums equal the release's
      `SHA256SUMS`; `ethos status` in the lane reports 0.2.0-beta.13.
- [ ] 1.2 Declare `provider.python-static` and `provider.python-behavior` for the two Python gates in
      `.ethos/profile.toml` (D1). Done when the lane's full proof reports no `gate_provider_legacy_name` for them.

## 2. Supply

- [x] 2.1 Move `cyclopts`, `coverage` and `ty` in `pyproject.toml` and resolve `uv.lock` again with `--upgrade` under
      the release age (D2, D6). Done when `uv lock --check` passes. In `bb8c58fb` uv 0.13.12 moved the three pins and
      `python-discovery`.
- [x] 2.2 Move uv to 0.13.12 in the Mise declaration, uv's required version, the two GitLab uv images and `setup-uv`
      v10.4.2, and `mise-action` to v5.5.0 with the GitLab Mise image 2026.12.2, each pinned by digest or commit (D2,
      D3, D4). Done when the projections render without drift and differ from the base only in these pins. They do in
      `bb8c58fb`.
- [x] 2.3 Move Node, ShellCheck, OpenSpec and Prettier, and resolve `package-lock.json` and `mise.lock` again (D2,
      D6). Done when governance passes. It passes on `bb8c58fb`.
- [x] 2.4 Move the Renovate image to 45.14.1 (D3, D5). Done when `mise run dependencies:check` and
      `mise run dependencies:inspect` pass with it. Both passed; the inventory extracted the `mise`, `npm`, `pep621`
      and `regex` managers.

## 3. Environment check

- [x] 3.1 Add the `environment` task and make the Python tasks depend on it (D7). Done when it passes on a
      bootstrapped checkout and fails, naming `mise run bootstrap`, on one whose environment differs from the lock. In
      `778d5265`, after `certifi` was moved off the lock in the lane's environment, `mise run quick` stopped with that
      message; after bootstrap it passed.
- [x] 3.2 State the check in CONTRIBUTING and record the Change under `## [Unreleased]` in `CHANGELOG.md`. Done when
      governance and the prose gate pass. Recorded in `778d5265`.

## 4. Verification

- [ ] 4.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves.
- [ ] 4.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer.
- [ ] 4.3 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes.
