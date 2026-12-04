## 1. ETHOS

- [ ] 1.1 Select 0.2.0-beta.13 in this lane with its `ethos hook install --runtime`, write the pin with
      `ethos lane repair-paradigm --pin` and lock it with `mise lock github:HengYangDS/ethos` (D1). Done when the lock
      changes only in ETHOS's entries and `ethos status` in the lane reports the pinned release.
- [ ] 1.2 Declare `provider.python-static` and `provider.python-behavior` for the two Python gates in
      `.ethos/profile.toml` (D1). Done when the lane's full proof reports no `gate_provider_legacy_name` for them.

## 2. Supply

- [ ] 2.1 Move `cyclopts`, `coverage` and `ty` in `pyproject.toml` and resolve `uv.lock` again with `--upgrade` under
      the release age (D2, D6). Done when `uv lock --check` passes.
- [ ] 2.2 Move uv to 0.13.12 in the Mise declaration, uv's required version, the two GitLab uv images and `setup-uv`
      v10.4.2, and `mise-action` to v5.5.0 with the GitLab Mise image 2026.12.2, each pinned by digest or commit
      (D2, D3, D4). Done when the projections render without drift and differ from the base only in these pins.
- [ ] 2.3 Move Node, ShellCheck, OpenSpec and Prettier, and resolve `package-lock.json` and `mise.lock` again (D2,
      D6). Done when governance passes.
- [ ] 2.4 Move the Renovate image to 45.14.1 (D3, D5). Done when `mise run dependencies:check` and
      `mise run dependencies:inspect` pass with it.

## 3. Environment check

- [ ] 3.1 Add the `environment` task and make the Python tasks depend on it (D7). Done when it passes on a
      bootstrapped checkout and fails, naming `mise run bootstrap`, on one whose environment differs from the lock.
- [ ] 3.2 State the check in CONTRIBUTING and record the Change under `## [Unreleased]` in `CHANGELOG.md`. Done when
      governance and the prose gate pass.

## 4. Verification

- [ ] 4.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves.
- [ ] 4.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer.
- [ ] 4.3 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes.
