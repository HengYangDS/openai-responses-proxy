## 1. ETHOS

- [x] 1.1 Select 0.2.0-beta.13 in this lane with its `ethos hook install --runtime`, write the pin with
      `ethos lane repair-paradigm --pin` and lock it with `mise lock github:HengYangDS/ethos` (D1). Done when the lock
      changes only in ETHOS's entries and `ethos status` in the lane reports the pinned release. In `53795dd0` the pin
      line changed alone and the lock changed in ETHOS's five entries, whose checksums equal the release's
      `SHA256SUMS`; `ethos status` in the lane reports 0.2.0-beta.13.
- [x] 1.2 Declare `provider.python-static` and `provider.python-behavior` for the two Python gates in
      `.ethos/profile.toml` (D1). Done when the lane's full proof reports no `gate_provider_legacy_name` for them.
      It reports none on `3df439ae`, the head the lane landed (proof attestation `2b692ec2`).

## 2. Supply

- [x] 2.1 Move `cyclopts`, `coverage` and `ty` in `pyproject.toml` and resolve `uv.lock` again with `--upgrade` under
      the release age (D2, D6). Done when `uv lock --check` passes. It passes on `bb8c58fb`, where uv 0.13.12 moved the
      three pins and `python-discovery`.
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

- [x] 3.1 Add the `environment` task, make the developer Python tasks depend on it and keep Forge governance outside
      it, as the `ci-diagnostics` delta states (D7). Done when it passes on a bootstrapped checkout, fails, naming the
      fix and bootstrap tasks, on one whose environment differs from the lock, and the test refuses a governance task
      that reaches it. On `f08925d1`, with `certifi` moved off the lock in the lane's environment, `mise run check`
      stopped at the check with uv's error and that message; after bootstrap the check passed. The test failed when
      `workflow-supply` was made to depend on the check again, and passes without.
- [x] 3.2 State the check in CONTRIBUTING and record the Change under `## [Unreleased]` in `CHANGELOG.md`. Done when
      governance and the prose gate pass. Both pass on `c0e608ec`.

## 4. Verification

- [x] 4.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves. Each passed on `3df439ae`, the head the proof attested (`2b692ec2`).
- [x] 4.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer. Reviewed on 2026-12-05 at `5bc87227`: one Critical (the check reached GitLab governance), two Important
      (Node's musl ARM64 source row; the npm advisory account and its decision record) and six Minor findings, all
      answered in `f08925d1`, `444ff900` and `c0e608ec`: the workflow tasks left the check, the test derives the
      developer tasks from the task graph, D6 records the source row and the `tar` decision, and the `ci-diagnostics`
      delta states the check.

The former task 4.3, the ETHOS full proof under a host ticket, carries no checkbox: the proof is a lifecycle
precondition, not a task, as CONTRIBUTING states. It passed on `3df439ae` under a host ticket before the lane landed
(attestation `2b692ec2`, 2026-12-05).
