## MODIFIED Requirements

### Requirement: Python compatibility and native release prove distinct facts

Each supported Python minor SHALL build and install the wheel and run the
complete non-native behavior inventory. Only the release session SHALL build
and black-box test the target-platform executable. One portable child-environment
contract SHALL preserve the native host substrate, isolate Proxy-owned roots,
and exclude Python discovery through the product `PATH`.

#### Scenario: The supported matrix runs

- **WHEN** the session of each supported Python minor executes
- **THEN** each tests the installed wheel rather than source-import fallback
- **AND** hosted jobs select minor release lines rather than one host-specific
  patch build
- **AND** platform-specific integration runs only on the platform that owns the
  real system call while synthetic wire fixtures remain portable.

#### Scenario: A native process environment is isolated

- **WHEN** black-box acceptance starts a packaged executable
- **THEN** the child environment derives the execution substrate from the
  current supported native host
- **AND** Proxy-owned user, payload, state, and command roots resolve only
  inside the test-owned workspace
- **AND** the product `PATH` contains no Python executable
- **AND** one platform-neutral contract supplies the environment on macOS and
  Linux.

#### Scenario: A native asset is accepted

- **WHEN** the release session packages a supported platform archive
- **THEN** help, version, status, handoff, manifest, and service behavior have
  passed through the built executable under the isolated native environment
- **AND** the archive is bound to the release-owned manifest.
