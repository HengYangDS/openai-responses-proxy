# A standing supply refresh at each Change's close

## Context

- The release age is declared once, 24 hours, in `.config/mise/config.toml`, and the requirement "Dependency updates
  follow release age and kind" holds every proposed update to it, with deliberate admission of toolchains, Actions,
  images, pre-1.0 and major versions. Renovate is the one proposal policy, and its maintenance run is manual: no Forge
  schedules it (`docs/governance/release-and-change-policy.md`, "Dependency maintenance").
- The supply moved in two Changes on purpose, `supply-latest-stable` (2026-11-29) and `ethos-beta-13-supply`
  (2026-12-05), each read from every registry by hand. On 2026-12-05 the owner decided that the refresh is
  standing: every Change moves the supply at its close, under the release age.
- `min_version` is the oldest Mise that the configuration accepts, held no newer than the Mise of any runner
  (`tests/forge/workflows/test_supply.py`). On 2026-12-05 the GitLab macOS runner ran 2026.11.14, which passed the
  floor and then failed `mise install --locked`: sigstore refused uv 0.13.12's attestation with "bad protocol
  version" (pipeline 21164, jobs 91453-91455). With 2026.12.3 the same jobs passed. Job 92236 of pipeline 21333 read
  `mise --version` as `2026.12.3 macos-arm64 (2026-12-04)` at 13:21:54Z.
- ETHOS's agent rules (its runtime's `resources/rules/agents.md`) say "A task checkbox is never a substitute for the
  executable exact-current proof precondition", and this repository's task rule separates implementation tasks from
  lifecycle preconditions. ETHOS's maintainers gave the order on 2026-12-05 with the precedent
  `test-budget-step-120`: tick the implementation tasks, archive the Change in its lane, prove the archived head,
  land. `ethos lane archive-change` needs no open task at the head it names.

## Goals / Non-Goals

The goals and non-goals are the proposal's.

## Decisions

### D1. The refresh is part of every Change, stated as a scenario of the existing requirement

The owner's rule changes when the supply is read, not how a release is admitted, so it joins "Dependency updates
follow release age and kind" as a SHALL and a scenario, and the policy's "Dependency maintenance" as a paragraph after
its list. The release
age, the security rule and deliberate admission keep their wording; the refresh applies them. A Change reads every
declared input before its proof, so the proof covers what moved. A pin that moves in its own way stays outside the
refresh: ETHOS's pin moves through `ethos lane repair-paradigm --pin` (`ethos-release-pin` D2), and its releases are
prereleases, which a stable-release reading does not list.

A separate supply Change at a fixed interval was the alternative; it is what Renovate's manual run already offers,
and it is how the supply fell behind between 2026-11-29 and 2026-12-04.

### D2. Read on 2026-12-05 at 13:37Z, every declaration at once

The reading derives each current pin from its declaration (`pyproject.toml`, `package.json`, `.config/mise/config.toml`,
`.config/mise/uv.toml`, `.config/ci/graph/toolchains.cue` and `.config/ci/peers/gitlab/pipeline.cue`), not from a list
kept beside them, and reads each candidate's publication time from its registry: PyPI, npm, nodejs.org, python.org and
GitHub Releases. Times below are UTC. A release qualifies at 24 hours and 30
minutes, the age plus Renovate's buffer, as in `supply-latest-stable` D1. Of 42 pins three moved:

| Pin                 | From      | To        | Published        |
| ------------------- | --------- | --------- | ---------------- |
| `cyclopts`          | 5.7.1     | 5.7.2     | 2026-12-03 20:52 |
| Renovate image      | 45.14.1   | 45.15.1   | 2026-12-04 12:56 |
| Mise (GitLab image) | 2026.12.2 | 2026.12.3 | 2026-12-04 11:40 |

Five pins have a newer release still inside the age: `cyclopts` 5.7.3, `filelock` 4.3.3, `ty` 1.2.0, uv 0.13.13 and
Renovate 45.15.3. The next Change's refresh reads them again.

`cyclopts` 5.7.2 has no advisory (OSV, 2026-12-05). Its fixes change behavior only for `Parameter(count=True)`,
`env_var_split`, `Final` and `ReadOnly` annotations and Pydantic aliases, none of which this repository uses. Each
image is pinned by the digest its tag named at the reading: `ghcr.io/jdx/mise:2026.12.3-debian` is `4af4af0f`,
`ghcr.io/renovatebot/renovate:45.15.1` is `0d37a781`.

### D3. The Mise floor follows its runners

`min_version` moves to 2026.12.3. Every runner runs it now: the GitLab image after this Change, GitHub through
`mise-action`, which installs the image's release, and the macOS runner (job 92236). A runner that falls behind stops
at Mise's own version check, which names the update, instead of failing later inside an attestation check that a
newer supply needs. The test holds the floor against the GitLab image's release and GitHub's `mise-action` version;
the macOS runner's own Mise is outside it, and job 92236 reads 2026.12.3.

### D4. The proof is no task

CONTRIBUTING states the order that Context's last bullet gives, and that the proof covers the archived head. This
Change follows it: its tasks hold only implementation and review, and the full proof runs after its archive. The two
landed Changes record their proofs the same way: `ethos-beta-13-supply` ticks 1.2 and 4.1 with the evidence of the
head it landed (`3df439ae`, attestation `2b692ec2`), and each of the two keeps its proof as a sentence outside the
task list, naming the attestation.

## Risks / Trade-offs

- Each Change carries supply moves beyond its subject, so its review and its proof cover them too. A move that breaks
  a gate blocks that Change; the lane then holds that one pin back and records why.
- A runner's Mise is outside the repository. Raising the floor makes an older runner fail at once rather than in the
  middle of an install; its owner updates it.

## Migration Plan

None: the moves land with the Change, and the next release carries `cyclopts` 5.7.2.

## Open Questions

None.
