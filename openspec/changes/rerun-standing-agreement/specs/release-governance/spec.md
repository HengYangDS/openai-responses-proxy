## MODIFIED Requirements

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

#### Scenario: A hosted job was never acquired

- **WHEN** a hosted job failed or was cancelled because no runner acquired it
- **AND** every other failed or cancelled job of that attempt is the same
- **THEN** the guide treats the cancellation as an infrastructure fact rather
  than a verdict on the change
- **AND** under the owner's standing agreement for a landing and its
  publications the guide reports the run and each rerun to the owner and
  reruns the unacquired jobs without asking again for each rerun, with at
  least 30 minutes between reruns
- **AND** a job a runner took ends the reruns as a verdict.
