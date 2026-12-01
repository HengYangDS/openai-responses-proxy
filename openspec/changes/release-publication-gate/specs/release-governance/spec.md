## ADDED Requirements

### Requirement: Publication starts from the tag's verified hosted evidence

A Forge publication SHALL write nothing to its Forge until that Forge's own tag CI for the exact release commit has
completed every declared required job successfully. The maintainer SHALL obtain the signed release bundle from the
one successful GitHub tag run of that commit, and only after it verifies against the release asset trust. These
checks SHALL read each Forge once and SHALL NOT wait for a running CI.

#### Scenario: The GitHub tag run has not passed

- **WHEN** the GitHub Verify run for the tag and commit is missing, ambiguous or still running, or a declared
  required job did not succeed
- **THEN** GitHub publication SHALL fail before it creates a Release or uploads an asset
- **AND** bundle acquisition SHALL fail without creating its output directory.

#### Scenario: The GitLab tag pipeline has not passed

- **WHEN** the GitLab tag pipeline for the tag and commit is missing, ambiguous or unsuccessful, a declared required
  job did not succeed, or the GitLab tag names another commit
- **THEN** GitLab publication SHALL fail before it uploads a package file or creates a Release.

#### Scenario: The signed bundle is acquired

- **WHEN** the GitHub tag run passed and the output path does not exist
- **THEN** bundle acquisition SHALL download that run's release bundle, verify its signed checksum set with the
  release asset trust, and only then expose it at the output path
- **AND** a bundle that fails download or verification SHALL leave no output directory
- **AND** an existing output path SHALL fail without being changed.

#### Scenario: Only one Forge's tag CI has passed

- **WHEN** one Forge's tag CI passed and the other's did not
- **THEN** the first MAY publish the unchanged bundle as one-sided publication
- **AND** the second SHALL refuse.
