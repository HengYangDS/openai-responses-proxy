## Why

On 2026-12-05 the owner asked that the supply chain move to its latest stable releases, and later the same day
decided that this is standing: every Change moves the supply at its close, under the repository's release age. The
dependency policy states only how Renovate proposes updates, one at a time, and no Renovate run is scheduled, so
nothing moved the supply between Changes. A reading on 2026-12-05 at 13:37Z found three pins behind their newest
release at the age: `cyclopts`, the Renovate image and the GitLab Mise image.

Separately, the GitLab macOS runner ran Mise 2026.11.14 on 2026-12-05, which the floor `min_version = "2026.11.14"`
admitted but which could not verify uv 0.13.12's attestation, so three jobs failed inside sigstore instead of at
Mise's own version check. The runner has run 2026.12.3 since then.

The Changes of this repository have also carried their full proof as a task box, so each landed with that box open
and stayed active until a later lane ticked it. ETHOS's agent rules say that a task checkbox is never a substitute
for the exact-current proof, and the repository's task rule separates implementation tasks from lifecycle
preconditions.

## What Changes

- The dependency policy states the owner's standing refresh: before it is archived, each Change's lane reads every
  declared supply input and moves each pin to its newest stable release that has passed the release age, under the
  existing rules on release age and kind.
- `cyclopts` moves to 5.7.2, and uv resolves `uv.lock` again.
- The GitLab Mise image moves to 2026.12.3, which GitHub's `jdx/mise-action` installs too, and `min_version` moves to
  2026.12.3, the Mise that every runner runs.
- The Renovate image of the local dependency-policy tasks moves to 45.15.1.
- CONTRIBUTING states a source-only Change's order: refresh its supply, tick the implementation tasks, archive the
  Change in its lane, run the full proof on the archived head, then land. The proof is not a task.
- `CHANGELOG.md` records the moves under Unreleased.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the requirement "Dependency updates follow release age and kind" gains the scenario "A
  Change reaches its close".

## Impact

`docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `pyproject.toml`, `uv.lock`,
`.config/mise/config.toml`, `.config/ci/graph/toolchains.cue`, and the Forge projections that change with them
(`.github/workflows/verify.yml` and `.gitlab-ci.yml`).

- **Local checks and hosted CI:** they run Mise 2026.12.3; a host or runner with an older Mise stops at Mise's version
  check.
- **Publication, installation and runtime:** the next release's assets bundle `cyclopts` 5.7.2. Installation and the
  running proxy do not change until that release is installed.
- **Lane housekeeping, not part of this Change's content:** the landed `ethos-beta-13-supply` ticks tasks 1.2 and 4.1
  and keeps 4.3 without a checkbox, and it and `python-3-14-only` are archived in this lane.
- **Non-goals:** releases younger than the age at the reading (`cyclopts` 5.7.3, `filelock` 4.3.3, `ty` 1.2.0, uv
  0.13.13, Renovate 45.15.3), which the next Change's refresh takes; scheduling Renovate; the GitLab publisher's
  credential, which its own Change moves.
