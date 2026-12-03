## ADDED Requirements

### Requirement: A Change's local checks do not repeat its proof

The repository's guides SHALL have a Change run the governance session before its full proof, and SHALL NOT have any
other local command run the proof's static-quality, coverage or test sessions for that head.

#### Scenario: A Change is ready for its proof

- **WHEN** a Change's head has passed the governance session and, if the Change edits the dependency proposal policy
  or an input it reads, the dependency-policy tasks
- **THEN** the guides SHALL direct its full proof to be queued
- **AND** they SHALL NOT direct the whole-tree check to run for that head.

#### Scenario: A check before the proof fails

- **WHEN** the governance session or a required dependency-policy task fails on a Change's head
- **THEN** the guides SHALL NOT direct a full proof to be queued for that head.

### Requirement: A landing is complete on a Forge when that Forge's runs pass

The Forge guide SHALL count a landing as complete on a Forge only after that Forge's CI runs for every ref the landing
published have passed.

#### Scenario: A Forge's run has not passed

- **WHEN** a Forge holds a ref the landing published and that Forge's CI run for it has not passed
- **THEN** the landing SHALL NOT be counted complete on that Forge
- **AND** the published ref SHALL count only as publication.

#### Scenario: Every run on a Forge has passed

- **WHEN** a Forge's CI runs for every ref the landing published have passed
- **THEN** the landing SHALL be counted complete on that Forge, whatever the other Forge's state.
