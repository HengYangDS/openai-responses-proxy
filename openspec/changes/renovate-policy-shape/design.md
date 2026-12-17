# Design

This design belongs to [proposal](proposal.md) and the delta in
[specs/release-governance/spec.md](specs/release-governance/spec.md).

## Context

- `.config/checks/renovate/renovate.json5` declares `"dependencyDashboard": { "enabled": false }`.
  Renovate 45.38.0, the image the repository pins in `.config/mise/config.toml`, declares
  `dependencyDashboard` as an object with an `enabled` boolean (default `false`) and ships a
  config migration from the legacy boolean. `mise run dependencies:check` (`--strict`)
  validates the base policy at rc=0, while the plain boolean `false` fails strict validation
  because Renovate reports that a config migration is necessary.
- `tests/forge/test_dependency_proposals.py` asserts routes, release age, the vulnerability
  rule and automerge admission, but not the type of any option.
- The same policy sets `automergeStrategy` to `"fast-forward"`. GitHub does not support that
  strategy: in the pinned image, Renovate's GitHub platform logs that fast-forward is not
  supported and falls back to the repository's merge method (`mapMergeStartegy` in
  `dist/modules/platform/github/common.js`). A Change makes no live Forge call here, so the
  fallback is read from the pinned image and not measured against GitHub. The publication
  policy requires the signed commit, so the Forge setting, not this option, is what keeps an
  automerged proposal unrewritten.

## Goals / Non-Goals

**Goals:** repository tests fail when an option whose Renovate type is boolean carries
another type; the policy's own text says where fast-forward is enforced; the policy stays
valid under `mise run dependencies:check --strict`.

**Non-Goals:** no change to any option value, to which updates are proposed, their release
age, automerge admission, concurrency limits or the Forge merge settings; no change to the
proposal workflow or the policy's inputs; no new dependency; no live GitHub or GitLab call.
The change is not breaking.

## Decisions

### D1. `dependencyDashboard` keeps the object form

The pinned Renovate 45.38.0 schema declares the option as an object whose `enabled` flag is
boolean and migrates a plain boolean to `{ "enabled": false }`. The policy keeps
`{ "enabled": false }`; changing it to `false` fails the repository's strict validator (see
Context).

### D2. The test pins option types, not the whole schema

Renovate's schema is not installed in this repository, so the test cannot validate against
it. Instead it names the options whose Renovate type is boolean — `ignoreUnstable`,
`osvVulnerabilityAlerts`, `automerge`, `platformAutomerge` — the `enabled` flag of
`dependencyDashboard`, and the automerge flag of the security rule and of each package rule,
and asserts `type(value) is bool`. Other option types are validated only by the pinned
Renovate validator, `mise run dependencies:check`; existing behavioural tests cover release
age and automerge admission.

### D3. Fast-forward is documented as a Forge setting

The option stays `"fast-forward"`; the policy description records that GitHub falls back to
the repository's merge method, so the merge settings own the guarantee.

## Alternatives considered

- Setting `dependencyDashboard` to the plain boolean `false`: rejected; the pinned strict
  validator reports that a config migration is necessary (Context).
- Removing `automergeStrategy` or switching to branch automerge: rejected; it changes an
  option value and the Forge behaviour, which is outside this change.
- Running the pinned Renovate validator from the repository test suite: rejected; it needs
  a local Docker engine, which `mise run quick` and a Change proof do not require.

## Risks / Trade-offs

- The test's list of options is a subset of Renovate's schema; a boolean option added later
  is checked only once it is added to the list. The list covers every boolean option and the
  dashboard flag the policy declares today.
- The description note does not change what Renovate does on GitHub; it only tells a reader
  that the repository's merge settings, not this option, decide how an automerged proposal
  lands.

## Rollback, evidence and boundaries

- Rollback: revert the change's commits. The policy's option values are unchanged, so the
  revert leaves only the previous description and removes the test.
- Evidence: the repository's own gates own it — `mise run quick` and the Change proof run
  the policy tests, and `mise run dependencies:check` runs the pinned strict validator.
  Hosted CI and publication are separate stages after the proof.
- External state: the change writes no Forge, credential, service or release artifact; the
  policy is parsed by tests and validated offline by the pinned image.
- Authority: the policy remains the only dependency proposal policy; Renovate's schema owns
  the option types, and this repository's tests pin the subset the policy declares.

## Independent review answers

The review of `6a28a8c2..9d9c68d1` raised no Critical or Important finding and four Minor
findings.

- Minor, spec scenario broader than the test: the scenario now names the boolean options and
  flags the test pins.
- Minor, design overstated non-boolean coverage: D2 now says other option types are
  validated only by `mise run dependencies:check`, with existing behavioural tests covering
  release age and automerge admission.
- Minor, `openspec/config.yaml` design rules: the design now links the proposal and spec
  delta, marks the change non-breaking, states that GitHub's fast-forward fallback is read
  from the pinned image because a Change makes no live Forge call, and adds rollback,
  evidence and external-state boundaries.
- Minor, unindented continuation in Context: the sentence was reworded so Prettier keeps the
  list item shape.
