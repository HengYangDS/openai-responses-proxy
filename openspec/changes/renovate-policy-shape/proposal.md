# Proposal

## Why

The dependency proposal policy `.config/checks/renovate/renovate.json5` sets
`dependencyDashboard` to an object with an `enabled` field. Renovate's configuration
schema types that option as a boolean, so Renovate rejects the whole policy during
configuration validation instead of proposing updates. The repository tests read the
policy's routes and ages but never the type of its options, so the invalid value passed
every gate.

## What Changes

- `dependencyDashboard` becomes the boolean `false`, as the schema requires.
- The policy's description states that `automergeStrategy: "fast-forward"` is honoured only
  where the Forge supports it: GitHub warns and falls back to the repository's merge method.
- A repository test asserts that every boolean option the policy declares is a boolean,
  including the automerge flag of the security rule and of each package rule.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the one dependency proposal policy declares every option with the
  type Renovate's configuration schema gives it, and repository tests fail on a wrong type.

## Impact

- `.config/checks/renovate/renovate.json5` and `tests/forge/test_dependency_proposals.py`.
- No product code, CLI, wire format, counter or release artifact changes.
- A maintenance run can load the policy again; no proposal behaviour changes.
