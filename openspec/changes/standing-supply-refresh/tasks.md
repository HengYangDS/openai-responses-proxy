## 1. Supply

- [ ] 1.1 Move `cyclopts` to 5.7.2 in `pyproject.toml` and resolve `uv.lock` again under the release age (D2). Done
      when `uv lock --check` passes and the cyclopts tests pass on the new pin.
- [ ] 1.2 Move the GitLab Mise image to `ghcr.io/jdx/mise:2026.12.3-debian@sha256:4af4af0f…` and `min_version` to
      2026.12.3 (D3). Done when the projections render without drift and differ from the base only in this pin, and
      the supply test passes.
- [ ] 1.3 Move the Renovate image to `ghcr.io/renovatebot/renovate:45.15.1@sha256:0d37a781…` (D2). Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass with it.

## 2. Policy and guide

- [ ] 2.1 State the standing refresh as the `release-governance` delta adds it: each Change's lane reads every
      declared supply input before its proof and moves what passed the release age, under the existing rules on age
      and kind (D1). Done when the policy's "Dependency maintenance" item and the delta's scenario say the same rule
      about when the refresh runs, who runs it and which rules it follows.
- [ ] 2.2 State a Change's order in CONTRIBUTING: tick the implementation tasks, archive the Change in its lane,
      run the full proof on the archived head, then land, and the proof is no task (D4). Done when the Change method
      says that order and the policy's quality section agrees with it.
- [ ] 2.3 Record the moves and the standing refresh under `## [Unreleased]` in `CHANGELOG.md`. Done when governance
      and the prose gate pass.

## 3. Verification

- [ ] 3.1 Pass the pre-queue checks and every test package that the interpreter matrix runs, on the head this
      Change is archived at. Done when each passes there.
- [ ] 3.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer.

## 4. Lane

- [ ] 4.1 Record the landed `ethos-beta-13-supply` in its own file: tick 1.2 and 4.1 with the head it landed
      (`3df439ae`) and the proof attestation `2b692ec2`, and keep 4.3's line without a checkbox, naming why it is no
      task. Done when the file carries those ticks and 4.3 has no checkbox.
- [ ] 4.2 Archive `ethos-beta-13-supply` and `python-3-14-only` in this lane (D4). Done when both sit under
      `openspec/changes/archive/` and `openspec validate --strict` passes.

The ETHOS full proof runs on the head this lane holds after 4.2, then the lane lands; neither is a task (D4). A
Change never records its own landing, archive or lane retirement as a completed task.
