## ADDED Requirements

### Requirement: Developer tasks refuse an environment that differs from the lock

Each developer task that runs Python tools from the checkout's environment without syncing it SHALL first compare
that environment with the Python lock, writing nothing, and SHALL stop when they differ, naming the task that
refreshes the lock and the bootstrap task. Forge jobs, which install their own environment, SHALL NOT reach the
comparison.

#### Scenario: The environment is stale

- **WHEN** a developer task runs in a checkout whose environment holds another version of a locked package
- **THEN** it stops before any Python tool runs, naming the bootstrap task
- **AND** it changes neither the environment nor the lock.

#### Scenario: The environment matches the lock

- **WHEN** a developer task runs in a checkout whose environment matches the lock
- **THEN** the comparison passes and the task runs.

#### Scenario: Forge governance runs in a partial environment

- **WHEN** a Forge job that syncs only some Python groups runs repository governance
- **THEN** governance does not run the comparison.
