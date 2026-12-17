# Proposal

## Why

The dependency proposal policy `.config/checks/renovate/renovate.json5` declares options
whose types Renovate's configuration schema fixes, but `tests/forge/test_dependency_proposals.py`
reads only the policy's routes, ages and admission flags, never the type of an option. A
wrongly typed option rejects the whole policy at configuration validation, and the only
gate that notices is the manual `mise run dependencies:check`, which needs a local Docker
engine; `mise run quick` and a Change proof do not run it.

The policy also sets `automergeStrategy` to `"fast-forward"`, which GitHub does not support:
Renovate logs a warning and falls back to the repository's merge method, yet the policy's
description did not say so.

## What Changes

- A repository test pins the type of every boolean option the policy declares, the `enabled`
  flag of its `dependencyDashboard` object, the security rule's automerge flag and each
  package rule's `enabled` and `automerge` flags.
- The policy's description states that `automergeStrategy: "fast-forward"` is a Forge
  setting: Renovate warns that GitHub does not support it and falls back to the repository's
  merge method, so the Forge's merge settings own whether an automerged proposal lands as the
  signed commit.

No option value changes. Renovate 45.38.0, the version the repository pins, declares
`dependencyDashboard` as an object with an `enabled` boolean and migrates a plain boolean to
that object, so the existing `{ "enabled": false }` is the shape the schema declares.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the one dependency proposal policy declares its options with the
  types Renovate's configuration schema declares, and repository tests fail when a boolean
  option or the dashboard's `enabled` flag carries another type.

## Impact

- `tests/forge/test_dependency_proposals.py` and `.config/checks/renovate/renovate.json5`
  (description text only).
- No policy option value, product code, CLI, wire format, counter or release artifact
  changes.
