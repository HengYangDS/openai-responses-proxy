## REMOVED Requirements

### Requirement: Tracked content holds no peer coordinates

**Reason**: The requirement named GitLab in the identity of its scenario "A test
needs a GitLab project". The obligation is restated positively as "Tracked
content names no publication peer coordinates" for the declared peer.

**Migration**: None. Publication fixtures use a fixture host and project
identifiers.

## ADDED Requirements

### Requirement: Tracked content names no publication peer coordinates

Tracked content SHALL identify a publication peer only by its declared id. The
peer's host, port, namespace, project path, and project ID SHALL come from the
clone's Git configuration.

#### Scenario: A test exercises publication fixtures

- **WHEN** a test exercises publication
- **THEN** it SHALL use fixture host and project identifiers
- **AND** it SHALL contain only fixture identity for the peer.

#### Scenario: A release is recorded in the changelog

- **WHEN** CHANGELOG records a release
- **THEN** it SHALL contain no comparison link or other peer URL.
