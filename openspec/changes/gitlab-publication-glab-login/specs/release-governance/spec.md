## MODIFIED Requirements

### Requirement: GitLab publication preserves credential semantics

The publication composition root SHALL require one declared GitLab credential
kind, read only that kind's own source, and send only its header:
`CI_JOB_TOKEN` with `JOB-TOKEN` for `job-token`, the product-scoped
private-token variable with `PRIVATE-TOKEN` for `private-token`, and the login
`glab` stores for the host of the declared API base, in its configuration or
the operating system keyring, with `Authorization: Bearer` for `glab`. It
SHALL NOT guess or fall through to another kind's source.

#### Scenario: A maintainer publishes outside GitLab CI

- **WHEN** the maintainer selects `private-token`
- **THEN** publication reads the product-scoped private-token variable
- **AND** every GitLab request uses `PRIVATE-TOKEN`
- **AND** an available `CI_JOB_TOKEN` cannot silently replace the selected credential.

#### Scenario: A maintainer publishes with the host's glab login

- **WHEN** the maintainer selects `glab` and the host holds a login for the host
  of the declared API base
- **THEN** every GitLab request carries `Authorization: Bearer` of that login
- **AND** neither `CI_JOB_TOKEN` nor the private-token variable can silently
  replace it.

#### Scenario: The host holds no login for that host

- **WHEN** the maintainer selects `glab` and the host holds no login for the host
  of the declared API base
- **THEN** publication stops before it sends any GitLab request
- **AND** its message names the `glab auth login` command.
