## ADDED Requirements

### Requirement: Publication starts from the tag's verified hosted evidence

A Forge publication SHALL write nothing to its Forge until that Forge's own tag CI for the exact release commit has
completed every declared required job successfully, and SHALL publish only a bundle of the tag's version that
verifies against the release asset trust. Bundle acquisition SHALL expose a bundle only from the one successful
GitHub tag run of the commit, after it verifies. These checks SHALL read each Forge's CI records once and SHALL NOT
wait for a running CI.

#### Scenario: The GitHub tag run has not passed

- **WHEN** the GitHub Verify run for the tag and commit is missing, ambiguous or still running, or a declared
  required job did not succeed
- **THEN** GitHub publication SHALL fail before it creates a Release or uploads an asset
- **AND** bundle acquisition SHALL fail without creating its output directory
- **AND** each SHALL have read the tag's runs once.

#### Scenario: The GitLab tag pipeline has not passed

- **WHEN** the GitLab push pipeline for the tag and commit is missing, ambiguous or unsuccessful, a declared required
  job did not succeed, or the GitLab tag names another commit
- **THEN** GitLab publication SHALL fail before it uploads a package file or creates a Release
- **AND** it SHALL have read the tag, the pipeline list, the pipeline and its jobs once each.

#### Scenario: The bundle is of another version

- **WHEN** a publication or bundle acquisition for tag `v<VERSION>` meets a signed bundle of another version
- **THEN** it SHALL fail before it writes anything to a Forge or exposes an output directory.

#### Scenario: The signed bundle is acquired

- **WHEN** the GitHub tag run passed and the output path does not exist
- **THEN** bundle acquisition SHALL download that run's release bundle, verify its signed checksum set with the
  release asset trust, and only then expose it at the output path
- **AND** a bundle that fails download or verification SHALL leave no output directory
- **AND** an existing output path, including one that appears during acquisition, SHALL fail without being changed.
