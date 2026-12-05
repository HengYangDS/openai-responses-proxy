## 1. Supply

- [ ] 1.1 Move `cyclopts` to 5.7.2 in `pyproject.toml` and resolve `uv.lock` again under the release age (D2). Done
      when `uv lock --check` passes and `tests/cli` passes on the new pin.
- [ ] 1.2 Move the GitLab Mise image to `ghcr.io/jdx/mise:2026.12.3-debian@sha256:4af4af0f…` and `min_version` to
      2026.12.3 (D3). Done when the projections render without drift and differ from the base only in this pin, and
      the supply test passes.
- [ ] 1.3 Move the Renovate image to `ghcr.io/renovatebot/renovate:45.15.1@sha256:0d37a781…` (D2). Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass with it.

## 2. Policy and guide

- [ ] 2.1 State the standing refresh as the `release-governance` delta adds it: each Change's lane reads every
      declared supply input before the Change is archived and moves each pin to its newest stable release that has
      passed the release age, under the existing rules on age and kind (D1). Done when the policy's "Dependency
      maintenance" text and the delta's SHALL and scenario say the same rule about when the refresh runs, who runs
      it and which rules it follows.
- [ ] 2.2 State a source-only Change's order in CONTRIBUTING: refresh its supply, tick the implementation tasks,
      archive the Change in its lane, run the full proof on the archived head, then land, and the proof is not a task
      (D4). Done when the Change method says that order, names the release policy for a Change that carries delivery,
      and the policy's quality section agrees with it.
- [ ] 2.3 Record the moves and the standing refresh under `## [Unreleased]` in `CHANGELOG.md`. Done when governance
      and the prose gate pass.

## 3. Verification

- [ ] 3.1 Pass the pre-queue checks and every test package that the interpreter matrix runs, on this Change's
      implementation head. Done when each passes on the head named here; the full proof then runs on the archived
      head, whose only later additions are the tick and archive commits.
- [ ] 3.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer.

## 4. Lane

- [ ] 4.1 Record the landed `ethos-beta-13-supply` in its own file: tick 1.2 and 4.1 with the head it landed
      (`3df439ae`) and the proof attestation `2b692ec2`, and keep the proof as a sentence outside the task list, as
      `python-3-14-only` now does. Done when neither landed Change carries a proof checkbox and each names its
      attestation.
- [ ] 4.2 Archive `ethos-beta-13-supply` and `python-3-14-only` in this lane with
      `ethos lane archive-change --change <name> --expect-head <head> --apply`, following each archive's guarded
      continuation. Done when both sit under `openspec/changes/archive/` and `openspec validate --strict` passes.

This Change's own archive follows 4.2 as a lifecycle step, then the ETHOS full proof runs on that head and the lane
lands; none of that is a task. A Change never records its own archive, landing or lane retirement as a completed task.
