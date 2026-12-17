## MODIFIED Requirements

### Requirement: One dependency proposal policy

The repository SHALL keep one Forge-neutral dependency proposal policy that
reads every pinned input from its authored manifest, lock or CUE declaration,
never from a Forge projection. A maintenance run SHALL compute candidates
against one selected Forge, and publication SHALL give the other Forge the same
signed object. The policy SHALL declare its options with the types Renovate's
configuration schema declares.

#### Scenario: A pinned input has a newer stable release

- **WHEN** a maintenance run calculates candidates
- **THEN** exactly one rule of the one policy reads every pinned input
- **AND** the run proposes at most one update branch at a time against `dev`.

#### Scenario: A second updater is configured

- **WHEN** a Dependabot configuration, a Forge-discovered Renovate
  configuration, or a Forge job that runs an updater appears
- **THEN** repository tests SHALL fail
- **AND** neither Forge can open a competing update for the same change.

#### Scenario: An option has the wrong type

- **WHEN** the policy gives a non-boolean value to `ignoreUnstable`,
  `osvVulnerabilityAlerts`, `automerge`, `platformAutomerge`, the security rule's
  `automerge`, a package rule's `enabled` or `automerge`, or the dependency
  dashboard's `enabled` flag
- **THEN** repository tests SHALL fail.
