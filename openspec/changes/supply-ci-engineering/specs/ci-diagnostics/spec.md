## ADDED Requirements

### Requirement: Native builder sessions refuse an option-like output argument

A native builder session SHALL refuse a first positional argument that begins
with `-` before building the native candidate and SHALL name the accepted
argument form.

#### Scenario: An option-like first argument is refused

- **WHEN** a native builder session receives a first positional argument that
  begins with `-`
- **THEN** the session stops with an error before building the candidate
- **AND** the error names an output directory and the optional
  `--basetemp=<path>` as the accepted form.

## MODIFIED Requirements

### Requirement: Hosted fixtures own deterministic repository and process identities

Hosted verification MUST create Git repositories with an explicit non-product
initial branch. Native handoff fixtures MUST capture every successor process
generation proven through expected health identity and MUST confirm those exact
generations have exited before their executable payload is removed. Quality
fixture Git commands SHALL run without inherited `GIT_*` state or personal
configuration. Workflow YAML fixtures SHALL restrict their resolver overrides
to their own loader.

#### Scenario: Host Git configuration differs

- **WHEN** a quality fixture creates an isolated repository
- **THEN** its initial branch is independent of the host's Git defaults
- **AND** no product integration ref is created implicitly.

#### Scenario: Host Git state points at another repository

- **WHEN** the host environment sets `GIT_DIR`, `GIT_WORK_TREE` or
  `GIT_INDEX_FILE` and a quality fixture runs Git in a temporary repository
- **THEN** the command addresses only the temporary repository
- **AND** the named repository and its index are unchanged.

#### Scenario: A workflow fixture loads YAML

- **WHEN** a workflow fixture parses a workflow file with its own loader
- **THEN** the boolean-resolver override applies only to that loader
- **AND** a later YAML load in the same process still parses booleans.

#### Scenario: Captured process later denies argv access

- **WHEN** expected health proves a native successor and captures its PID,
  executable, and creation time
- **AND** a later argv lookup is unavailable during process exit
- **THEN** teardown terminates the captured PID generation without relying on
  that later argv lookup
- **AND** payload deletion starts only after the generation is absent.

#### Scenario: A captured PID is reused

- **WHEN** the current process creation time differs from the captured value
- **THEN** teardown treats the captured generation as absent
- **AND** does not signal the new process.

#### Scenario: Process inventory omits a serving successor

- **WHEN** a native handoff fixture has captured the successor at bound health
- **THEN** teardown still terminates that exact generation
- **AND** inventory remains only a secondary discovery path.
