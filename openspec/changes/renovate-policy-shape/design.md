# Design

## Context

- `.config/checks/renovate/renovate.json5` declares `"dependencyDashboard": { "enabled": false }`.
  Renovate's configuration schema types `dependencyDashboard` as a boolean, default `false`.
- `tests/forge/test_dependency_proposals.py` asserts routes, release age, the vulnerability
  rule and automerge admission, but not the type of any option.
- The same policy sets `automergeStrategy` to `"fast-forward"`. GitHub does not support that
  strategy: Renovate logs a warning and falls back to the repository's configured merge
  method. GitLab uses the project's merge-method setting. The publication policy requires
  the signed commit, so the Forge setting, not this option, is what keeps an automerged
  proposal unrewritten.

## Goals / Non-Goals

**Goals:** the policy validates against Renovate's schema; a repository test fails when a
boolean option is given a non-boolean value; the policy's own text says where fast-forward
is enforced.

**Non-Goals:** no change to which updates are proposed, their release age, automerge
admission, concurrency limits or the Forge merge settings; no change to the proposal
workflow or the policy's inputs; no new dependency.

## Decisions

### D1. `dependencyDashboard` is the boolean `false`

Renovate's schema types the option as boolean. `false` keeps the dashboard off exactly as
the object intended.

### D2. The test pins option types, not the whole schema

Renovate's schema is remote and not installed in this repository, so the test cannot
validate against it. Instead it names the options whose Renovate type is boolean —
`dependencyDashboard`, `ignoreUnstable`, `osvVulnerabilityAlerts`, `automerge`,
`platformAutomerge` — and the automerge flag of the security rule and of each package
rule, and asserts `type(value) is bool`. Other option types stay covered by their own
behavioural tests (release age, automerge admission).

### D3. Fast-forward is documented as a Forge setting

The option stays `"fast-forward"`; the policy description records that GitHub falls back to
the repository's merge method, so the merge settings own the guarantee.

## Risks / Trade-offs

- The test's list of boolean options is a subset of Renovate's schema; a boolean option
  added later is checked only once it is added to the list. The list covers every boolean
  option the policy declares today.
- Setting `dependencyDashboard` to `false` is the schema default; behaviour is unchanged
  for a valid policy.
