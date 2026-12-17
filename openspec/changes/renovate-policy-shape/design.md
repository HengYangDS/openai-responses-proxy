# Design

## Context

- `.config/checks/renovate/renovate.json5` declares `"dependencyDashboard": { "enabled": false }`.
  Renovate 45.38.0, the image the repository pins in `.config/mise/config.toml`, declares
  `dependencyDashboard` as an object with an `enabled` boolean (default `false`) and ships a
  config migration from the legacy boolean. `mise run dependencies:check` (`--strict`)
  validates the policy unchanged at rc=0, while the plain boolean `false` fails with `Config
migration necessary`.
- `tests/forge/test_dependency_proposals.py` asserts routes, release age, the vulnerability
  rule and automerge admission, but not the type of any option.
- The same policy sets `automergeStrategy` to `"fast-forward"`. GitHub does not support that
  strategy: Renovate's GitHub platform logs a warning and falls back to the repository's
  configured merge method (`mapMergeStartegy` in the pinned image). The publication policy
  requires the signed commit, so the Forge setting, not this option, is what keeps an
  automerged proposal unrewritten.

## Goals / Non-Goals

**Goals:** repository tests fail when an option whose Renovate type is boolean carries
another type; the policy's own text says where fast-forward is enforced; the policy stays
valid under `mise run dependencies:check --strict`.

**Non-Goals:** no change to any option value, to which updates are proposed, their release
age, automerge admission, concurrency limits or the Forge merge settings; no change to the
proposal workflow or the policy's inputs; no new dependency.

## Decisions

### D1. `dependencyDashboard` keeps the object form

The pinned Renovate 45.38.0 schema declares the option as an object whose `enabled` flag is
boolean and migrates a plain boolean to `{ "enabled": false }`. The policy keeps
`{ "enabled": false }`; changing it to `false` fails the repository's strict validator.

### D2. The test pins option types, not the whole schema

Renovate's schema is not installed in this repository, so the test cannot validate against
it. Instead it names the options whose Renovate type is boolean — `ignoreUnstable`,
`osvVulnerabilityAlerts`, `automerge`, `platformAutomerge` — the `enabled` flag of
`dependencyDashboard`, and the automerge flag of the security rule and of each package rule,
and asserts `type(value) is bool`. Other option types stay covered by their own behavioural
tests (release age, automerge admission) and by `mise run dependencies:check`.

### D3. Fast-forward is documented as a Forge setting

The option stays `"fast-forward"`; the policy description records that GitHub falls back to
the repository's merge method, so the merge settings own the guarantee.

## Risks / Trade-offs

- The test's list of options is a subset of Renovate's schema; a boolean option added later
  is checked only once it is added to the list. The list covers every boolean option and the
  dashboard flag the policy declares today.
- The description note does not change what Renovate does on GitHub; it only tells a reader
  that the repository's merge settings, not this option, decide how an automerged proposal
  lands.
