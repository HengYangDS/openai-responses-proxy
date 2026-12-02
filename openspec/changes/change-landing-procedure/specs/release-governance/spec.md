## ADDED Requirements

### Requirement: A Change runs its long sessions once and lands per Forge

The repository's guides SHALL order a Change's checks so that its quick sessions run before its full proof and no
other command runs the proof's coverage and test sessions for that head. They SHALL count a landing as complete on a
Forge only after that Forge's `dev` run for the landed head has passed.

#### Scenario: A Change is ready for its proof

- **WHEN** a Change's head has passed the governance and static-quality sessions and, if it touches a dependency
  input, the dependency-policy check
- **THEN** its full proof SHALL be queued once
- **AND** the whole-tree check SHALL NOT also run for that head.

#### Scenario: A quick session fails

- **WHEN** the governance or static-quality session, or a required dependency-policy check, fails on a Change's head
- **THEN** no full proof SHALL be queued for that head.

#### Scenario: A Forge's dev run has not passed

- **WHEN** a Forge's `dev` names the landed head and that Forge's `dev` run for it has failed or not finished
- **THEN** the landing SHALL NOT be counted complete on that Forge
- **AND** the published ref SHALL count only as publication.
