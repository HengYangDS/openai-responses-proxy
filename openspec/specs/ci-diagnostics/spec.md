# Verification Diagnostics

## Purpose

Define one repository-owned verification graph whose successful output is
quiet, reproducible, cross-platform, and sufficient to reject incomplete
product or release candidates.

## Requirements

### Requirement: Successful verification output is pristine

Passing tests, quality checks, builds, and expected operational-failure probes
SHALL emit no unhandled traceback, warning, `socketserver` exception banner,
package-install warning, false success, or private path. Expected peer
disconnects MAY be suppressed only by the fixture that creates them.

#### Scenario: A test leaks a warning or server exception

- **WHEN** the underlying process exits zero but emits an unhandled warning or
  exception banner
- **THEN** the repository-owned gate fails
- **AND** a Forge cannot report that revision as verified.

#### Scenario: A clean gate succeeds

- **WHEN** quick, quality, matrix, or release verification completes
- **THEN** its log ends with one concise receipt
- **AND** the checkout contains no bytecode, coverage, Ruff, or build cache
  created by that gate.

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

### Requirement: Coverage is strict and host-independent

The complete behavior suite SHALL keep aggregate and every semantic package's
statement and branch ratios above the floor declared by the canonical coverage
policy. The policy SHALL state its risk model, exact measurement,
false-positive cost, remediation path, and review condition. File-level ratios
MAY be reported for diagnosis but SHALL NOT independently block promotion.

#### Scenario: a quality gate succeeds

- **WHEN** coverage is evaluated for the exact candidate tree
- **THEN** aggregate and semantic-package ratios satisfy the canonical policy
- **AND** no duplicated threshold or file-sized ratio changes the verdict.

#### Scenario: A quality gate succeeds

- **WHEN** coverage is reported for the exact candidate tree
- **THEN** every aggregate and semantic-package ratio satisfies the canonical policy
- **AND** no required test is skipped merely because the quality host differs from the modeled platform.

#### Scenario: platform behavior contributes coverage

- **WHEN** a platform branch cannot execute natively on the quality host
- **THEN** explicit semantic inputs exercise the branch without host spoofing
- **AND** no exclusion or CI-only production condition substitutes for behavior.

### Requirement: Hosted setup is deterministic and contention-free

GitHub workflows SHALL initialize Git explicitly, and concurrent Python matrix
jobs SHALL use distinct `setup-uv` cache identities.

#### Scenario: Hosted verification runs concurrently

- **WHEN** supported Python versions execute in parallel
- **THEN** each macOS matrix job uses its interpreter as the cache suffix
- **AND** Git resolves `main` without an initialization hint
- **AND** no verification, release, or provenance gate is weakened

### Requirement: Terminal candidate integration is exact and local

A proven work lane SHALL advance the local candidate only through an explicit
compare-and-swap authority bound to the complete accumulated lane delta.

#### Scenario: The candidate remains the observed ancestor

- **WHEN** full proof passes for the clean archived work-lane HEAD
- **THEN** ETHOS SHALL move `candidate/dev` only from the previously observed ref
- **AND** any candidate, Lease, tree, or proof drift SHALL fail closed
- **AND** no remote Forge SHALL be queried or mutated.

### Requirement: Quality policy has explicit owners

The repository SHALL keep tool-native and repository-level quality policy in
one explicit owner per concern, while ETHOS registers executable gates. A gate
that ETHOS runs before the proof is admitted to the host SHALL run static checks
only; every behavior run, the coverage floor included, SHALL belong to a test
gate.

#### Scenario: A quality gate is planned

- **WHEN** ETHOS plans or executes the Proxy quality proof
- **THEN** its Nox command consumes the tracked policy owners
- **AND** `pyproject.toml` does not duplicate lint, test, type, coverage, or
  repository-structure policy.

#### Scenario: A proof runs its readiness tier

- **WHEN** a full proof runs the gates that come before its host ticket
- **THEN** no pytest case runs among them
- **AND** the behavior suite on every supported Python, with the coverage floor
  on the compatibility floor, runs in a test gate inside the ticket.

### Requirement: Commit semantics are machine checked

The repository SHALL admit human commit subjects only through one scoped
Conventional Commit grammar and SHALL classify generated lifecycle commits
through explicit semantic patterns.

#### Scenario: A human commit omits its semantic scope

- **WHEN** repository quality validates its subject
- **THEN** the commit is rejected before publication.

### Requirement: Commit grammar follows the checkout's available integration boundary

Commit-subject verification MUST validate the change range after the most local
available integration boundary without requiring local governance refs in a
Forge checkout.

#### Scenario: A Work Lane has a candidate boundary

- **WHEN** `candidate/dev` is available
- **THEN** only commits after that candidate boundary are checked
- **AND** an invalid Work Lane subject is rejected.

#### Scenario: A Forge tag checkout has no candidate ref

- **WHEN** the checkout exposes `origin/dev` or `origin/main` but no `candidate/dev`
- **THEN** the available remote integration ref is used as the boundary
- **AND** an invalid subject after that boundary is rejected
- **AND** no candidate or Work Lane ref is published to satisfy the checker.

#### Scenario: No integration boundary is available

- **WHEN** the repository has Git history but none of the declared integration refs
- **THEN** all available history is checked
- **AND** history unavailability remains a fail-closed diagnostic.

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

### Requirement: Forge release projections use one exact common runtime

The repository SHALL define one immutable runtime identity for the Linux native
asset its declared builder produces.

#### Scenario: Independent Linux builders select the release runtime

- **WHEN** the GitHub Linux release job builds the Linux release asset
- **THEN** it uses the repository-owned image digest for the declared `linux-x86_64` release platform
- **AND** it materializes the release commit at the canonical build root
- **AND** the build consumes only repository-owned sources and artifacts.

### Requirement: Native release payloads are reproducible

Native release payloads SHALL contain only runtime-required bytes and portable
metadata. The release build SHALL remove installer-local metadata and repair
its inventory before native executable freezing. Every platform built by the
declared GitHub builder from the same accepted source and locked toolchain SHALL
publish byte-identical archives, manifests, and checksum entries.

#### Scenario: Equivalent source is built from distinct checkout roots

- **WHEN** the same release commit is installed and built twice in the declared
  runtime with different checkout paths or installer timestamps
- **THEN** the frozen executable inputs and resulting common-platform archives
  are byte-identical
- **AND** no checkout path, installer timestamp, installer cache record, or
  runner-private metadata is present.

#### Scenario: Independently published common assets are compared

- **WHEN** the GitHub peer publishes a release version
- **THEN** a read-only publication audit downloads each supported platform asset
  and its manifest from the peer
- **AND** their SHA-256 digests equal the signed release checksum inventory
  before installation is accepted.

#### Scenario: A builder drifts from the declared runtime

- **WHEN** a build uses a different image, Python patch release, toolchain, or
  non-normalized installed distribution
- **THEN** release verification fails before publication.

### Requirement: Hosted native asset jobs preserve path identity

A hosted native asset job SHALL write each accepted platform bundle to the exact directory consumed by its artifact uploader across every process, container, and host boundary.

#### Scenario: Linux build runs in a job container

- **WHEN** the pinned Linux release container builds and accepts the native asset
- **THEN** the output directory is mounted into both the container and host action
- **AND** the upload action reads that exact directory without path translation
- **AND** the accepted directory is the GitHub Linux job's upload input.

### Requirement: Container and action paths share one mounted workspace

The GitHub Linux release job SHALL write its output through the container's
runtime `GITHUB_WORKSPACE` path. The upload action SHALL read the equivalent
`${{ github.workspace }}` path.

#### Scenario: Linux native asset crosses the container boundary

- **WHEN** the tagged Linux job builds the native release asset
- **THEN** the container writes below `$GITHUB_WORKSPACE/.release-assets`
- **AND** the upload action reads `${{ github.workspace }}/.release-assets`

### Requirement: Dependency-minimal verification

Hosted verification MUST install only the locked tools required to execute its
declared checks. Native release builders MUST remain in a distinct release
group and MUST be installed only by the native release session.

#### Scenario: Quality verification runs without PyInstaller

- **WHEN** a Python quality or release-metadata job prepares its environment
- **THEN** it installs the `quality` dependency group
- **AND** it does not resolve or install PyInstaller
- **AND** a native release build explicitly installs both `quality` and
  `release`.

### Requirement: Hosted fixtures do not depend on the runner's default branch

Repository tests SHALL reach the intended Forge behavior without depending on a
runner's Git default branch.

#### Scenario: Clone already has `main`

- **WHEN** a hosted Git configuration makes `main` the clone's current branch
- **THEN** the tag-pruning fixture still publishes and clones its explicitly
  named `main`
- **AND** continues to test tag pruning rather than fixture setup

### Requirement: Native bundle containment uses resolved paths

Release assembly MUST accept a member that resolves inside the resolved bundle
and MUST reject a member that resolves outside it.

#### Scenario: A symlink resolves outside the bundle

- **WHEN** a member resolves outside the canonical bundle boundary
- **THEN** release assembly fails closed
- **AND** publishes no asset from that invocation

#### Scenario: A bundle contains internal symlinks

- **WHEN** a bundle member is a symlink that resolves inside the bundle
- **THEN** release assembly materializes the link's target at the member's
  logical path
- **AND** rejects links that resolve outside the bundle

### Requirement: Native handoff fixtures remove temporary bundles after process exit

Native release acceptance MUST terminate and re-observe every fixture-owned
proxy process before removing its copied bundle, and MUST fail if that removal
fails.

#### Scenario: Every fixture-owned process has exited

- **WHEN** every fixture-owned proxy process has exited
- **THEN** acceptance removes the copied bundle once
- **AND** starts that removal only after the exit is observed

#### Scenario: Payload cleanup fails

- **WHEN** payload cleanup reports any error
- **THEN** acceptance fails immediately
- **AND** does not hide the residual payload

### Requirement: Clean-room verification follows the locked repository environment

The repository SHALL expose one cross-platform developer entrypoint that
selects locked tools, reconstructs Work-Lane-local mutable environments, and
runs the same semantic verification graph consumed by the GitHub workflow. Its
declared environment SHALL disable the user site and bind uv and npm to the
repository's own configuration.

#### Scenario: A fresh checkout is bootstrapped

- **WHEN** the repository has no local virtual environment, Nox environment,
  Node modules, build output, coverage data, or test temporary state
- **THEN** the documented bootstrap task syncs every locked Python group,
  installs the locked Node modules without their scripts and verifies their
  registry signatures.

#### Scenario: Operator uv configuration is present

- **WHEN** the developer entrypoint, Nox or a projected project job launches uv
- **THEN** it selects the repository's native configuration explicitly
- **AND** inherited configuration paths and discovery-disable settings cannot
  replace its version and installation policy
- **AND** external source preparation retains the external repository's policy.

### Requirement: Native process acceptance preserves the host substrate

Black-box native acceptance SHALL derive the child environment from the current
supported host, remove inherited Proxy and Python injection state, redirect all
product-owned roots, and make Python undiscoverable through the product `PATH`.
One semantic owner SHALL supply that environment to fixtures, packaged CLI
contracts, and release verification on macOS and Linux.

#### Scenario: A packaged executable runs without Python discovery

- **WHEN** help, version, status, prewarm, or another self-contained public
  command runs under native acceptance
- **THEN** the executable cannot resolve Python through `PATH`
- **AND** the operating-system execution substrate remains available
- **AND** no platform allow-list or single-platform environment exception is used.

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

### Requirement: Repository verification has one owner

Nox SHALL own the complete formatting, lint, typing, security, dependency,
documentation-link, architecture, test, release, and platform verification
graph, and the GitHub workflow SHALL project that graph without a second
verification implementation.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** The committed uv lock SHALL own Python tool resolution, and project
  metadata SHALL declare the exact current stable uv bootstrap used by local and
  hosted verification. Warnings of tests, Nox sessions and type checks,
  tracebacks, skipped required platforms, and missing runners SHALL NOT be
  represented as success. A pending release heading SHALL match `VERSION` and
  SHALL NOT be dated after the current UTC day before the GitHub release is
  prepared.

#### Scenario: A clean checkout is verified

- **WHEN** a contributor or the GitHub workflow installs the declared uv
  bootstrap and runs the repository command
- **THEN** the lock supplies every runtime and quality dependency
- **AND** Nox resolves the Python matrix from `.config/ci/python-versions`
- **AND** no ambient user site, another repository environment, or unpinned
  package resolution contributes to success.

#### Scenario: Release preparation crosses a UTC date boundary

- **WHEN** a pending version has not been tagged and the current UTC day
  advances past its Changelog date
- **THEN** the prepared heading stays valid without an edit
- **AND** a heading dated after the current UTC day fails closed before proof,
  tagging, or publication.

#### Scenario: Product tags are checked

- **WHEN** local or hosted verification validates release history
- **THEN** it checks the product SemVer tags no newer than the checkout's
  `VERSION`, independently of commit ancestry, and their Changelog headings
  from the exact source checkout
- **AND** tag creation time is not required to equal the Changelog date
- **AND** no Forge name or provider-specific tag namespace enters product metadata.

#### Scenario: The uv bootstrap advances

- **WHEN** the current stable uv patch is available
- **THEN** project metadata and its executable contract name that same exact version
- **AND** the dependency lock and product runtime semantics remain unchanged.

### Requirement: Hosted product tools run in the locked product environment

Hosted jobs SHALL install the product runtime and locked repository tooling
before executing dependency-bearing repository modules. Repository-only tools
and their tests SHALL run through the selected interpreter's import-safe module
entrypoint.

#### Scenario: Release metadata executes on GitHub

- **WHEN** the GitHub `tag-metadata` or `accepted-source` job validates release metadata
- **THEN** it installs the complete environment from `uv.lock`
- **AND** the product CLI dependencies are importable.

#### Scenario: Repository quality executes in the GitHub workflow

- **WHEN** a GitHub job invokes repository quality checks
- **THEN** it uses the package-aware module entrypoint
- **AND** release chronology tests receive complete tag history.

#### Scenario: GitHub resolves the supported Python matrix

- **WHEN** the GitHub `python-matrix` job resolves the supported Python lines
- **THEN** it syncs every locked Python group and invokes
  `tools.quality.python_matrix` through `python -m`
- **AND** the workflow outputs the projected floor, latest, release Python, and
  Linux release image
- **AND** no workflow-local parser duplicates the matrix semantics.

#### Scenario: Release repository tests execute on GitHub

- **WHEN** the GitHub `tag-metadata` job runs repository tests from its release tooling suites
- **THEN** it invokes pytest through the selected synchronized interpreter
- **AND** repository `tools` modules remain importable without `PYTHONPATH`
  injection or a compatibility package.

### Requirement: Supply-chain pins follow one declaration and stay current

Supported runtimes, direct quality and packaging dependencies, hosted Actions,
CI images, and release tools SHALL use current stable releases through one
repository-owned declaration for each ecosystem.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** The committed uv lock SHALL own transitive closure, hosted Actions
  SHALL use immutable revisions, the Linux release image SHALL bind the
  projected native release Python version to an immutable registry digest, and
  hosted jobs SHALL select UV through `.config/mise/uv.toml`. CI SHALL consume
  those authorities rather than duplicate version literals or retain obsolete
  compatibility fallbacks.

#### Scenario: The Linux release image is selected

- **WHEN** a job selects the Linux release image
- **THEN** the reference contains the projected native release Python version and a SHA-256 digest
- **AND** both the image version and the Python version match their repository-owned declarations
- **AND** tests derive these relations instead of duplicating the concrete pins.

#### Scenario: The Linux release image names another Python version

- **WHEN** the image names a Python version other than the projected native
  release Python version, or is not digest-pinned
- **THEN** matrix projection fails before a job consumes the image
- **AND** the diagnostic states that the Linux release runtime is unavailable
  or mutable.

#### Scenario: A Python repository tool runs in the locked environment

- **WHEN** verification or publication invokes Nox, pytest, or a repository module
- **THEN** UV selects the Python executable synchronized for that job
- **AND** the repository-local Python install and cache directories remain in use
- **AND** no ambient interpreter or implicit Python download contributes to success.

#### Scenario: The supply chain advances

- **WHEN** an audited stable dependency, hosted Action release, or CI base image
  supersedes the repository pin
- **THEN** its existing SSOT is updated without adding a parallel version owner
- **AND** lock, workflow, and repository quality contracts pass together.

#### Scenario: A stable transitive dependency advances

- **WHEN** the declared uv resolver selects a newer stable transitive dependency
- **THEN** the repository SHALL update only `uv.lock`
- **AND** a repeated resolution SHALL produce no further diff
- **AND** the complete locked verification graph SHALL pass before integration.

### Requirement: A patch release has one source identity and one GitHub projection

`VERSION`, package metadata, Changelog, documentation, signed tag, and assets
SHALL derive from one accepted local commit. The release tag SHALL be signed
once as one local Git tag object and pushed unchanged to the declared GitHub
peer. The GitHub peer SHALL run its CI result and publish independently of local
verification.

#### Scenario: The declared peer publishes the current patch

- **WHEN** local exact-HEAD proof passes and the signed local tag exists
- **THEN** GitHub receives the same commit OID and tag object OID
- **AND** it publishes its own CI result, Release record, and complete assets
- **AND** a later read-only audit compares exact identities and payload digests.

#### Scenario: The publication peer is unavailable

- **WHEN** GitHub cannot publish
- **THEN** local verification, packaging, installation, runtime acceptance,
  update, rollback, and uninstall remain executable
- **AND** no local or peer Git object is rewritten to conceal the failure.

#### Scenario: A release asset is installed

- **WHEN** an operator installs the platform archive for the value in `VERSION`
- **THEN** the installer verifies the complete release set and external trust anchor before mutation
- **AND** the installed executable reports that exact version and passes runtime acceptance.

#### Scenario: Accepted source advances after a release

- **WHEN** an accepted unreleased repair changes the source tree after the
  version in the latest immutable tag
- **THEN** `VERSION` advances to one newer SemVer patch before publication
- **AND** the Changelog records the repair under that same version
- **AND** existing tags, runs, Releases, and assets remain unchanged.

### Requirement: Publication topology declares one peer collection

The repository SHALL declare local verification and installation once and
represent each remote publication plane as one peer in the same collection.
Forge-specific scalar aliases SHALL NOT be accepted as parallel configuration
owners.

#### Scenario: The declared peer compiles from the release declaration

- **WHEN** publication readiness compiles the repository release declaration
- **THEN** the compiled peers equal the declared GitHub peer with its own Git remote and CI surface
- **AND** no scalar alias supplies credentials, jobs, tags, Releases, or assets for it.

#### Scenario: A retired scalar field returns

- **WHEN** the publication table contains a Forge-specific remote or CI scalar
- **THEN** repository quality rejects the declaration
- **AND** no compatibility reader or inferred default peer is used.

### Requirement: Hosted verification bootstrap uses locked repository supply

Hosted verification SHALL use repository-owned locked supply. GitHub jobs SHALL
select UV from `.config/mise/uv.toml` and Python from the supported matrix and
the CUE release declaration, retaining that synchronized identity in one
target-platform cache. `uv.lock` SHALL own dependencies, and CUE SHALL generate
`.config/ci/python-versions` and the GitHub workflow projection.

#### Scenario: A fresh GitHub Linux job starts verification

- **WHEN** a GitHub Ubuntu job starts a verification job with an empty project workspace
- **THEN** `setup-python` and `setup-uv` select the projected Python version and the locked UV version
- **AND** the job installs repository dependencies from `uv.lock`
- **AND** it does not bootstrap UV through pip or download a non-matrix Python
  runtime before invoking the repository-owned Nox graph
- **AND** subsequent no-sync commands use the synchronized Python identity
- **AND** locked packages and UV-managed interpreters reuse one target-platform
  cache.

#### Scenario: A GitHub macOS job starts verification

- **WHEN** a GitHub macOS job starts the Python job with an empty project workspace
- **THEN** `setup-python` selects the matrix interpreter
- **AND** `setup-uv` reads its version file from `.config/mise/uv.toml` and its
  cache suffix names the job and matrix index
- **AND** the job installs repository dependencies from `uv.lock`
- **AND** the job runs the tests of its matrix interpreter through the synchronized
  built environment.

#### Scenario: A runner cache is empty or unavailable

- **WHEN** no reusable dependency cache is present
- **THEN** the job remains correct from its selected locked tools and the
  committed lock
- **AND** cache absence can affect duration but not dependency authority or
  verification semantics.

#### Scenario: The supported Python matrix executes

- **WHEN** GitHub runs all Python compatibility sessions
- **THEN** the CUE declaration is the only supported-version inventory
- **AND** `.config/ci/python-versions` is its tracked text projection for native consumers
- **AND** additional matrix interpreters may be acquired by UV and stored in
  the declared target-platform cache
- **AND** their patch versions and installation paths do not become a second
  repository authority.

#### Scenario: The supported Python declaration changes

- **WHEN** the native projection checker finds a matrix or GitHub workflow file
  that differs from the CUE declaration
- **THEN** it refuses without changing any file
- **AND** explicit regeneration updates every declared projection
- **AND** a second generation is byte-identical and unrelated files are preserved.

### Requirement: Published lineage compares exact current identity

The parity audit SHALL require local and every selected peer's current branch
OIDs and release tag object OIDs to be equal. Equal trees or an equal ordered
tree suffix SHALL NOT substitute for exact object identity.

#### Scenario: Selected peer tips have equal trees but different commits

- **WHEN** a selected peer points to a commit OID that differs from the local
  source OID or from another selected peer's, while the trees are equal
- **THEN** parity fails
- **AND** publication remains incomplete until every selected ref equals the local source OID.

### Requirement: Platform runners come from one declaration

The CI graph SHALL name each supported platform's runner once for the declared
GitHub peer, and the GitHub workflow SHALL take its runner selectors from it.
GitHub SHALL run the Python compatibility job on macOS for every supported
Python minor line from one job declaration, and a failure SHALL fail its
pipeline.

#### Scenario: A platform's runner changes

- **WHEN** the declaration names a different GitHub runner for one platform
- **THEN** regenerating the projection changes the runner selector of the GitHub
  jobs for that platform
- **AND** no adapter names the runner of a declared platform itself.

#### Scenario: GitHub verifies Python on macOS

- **WHEN** GitHub runs the product proof
- **THEN** the macOS Python job runs on the declared macOS runner once for each
  supported Python minor line.

### Requirement: GitHub jobs run on declared native runners

Hosted jobs SHALL run on the GitHub runners declared in
`.config/ci/graph/platforms.cue`, use supported native shells and filesystem
semantics, install their explicit operating-system prerequisites, and reach a
terminal result. A container whose user does not own the GitHub checkout SHALL
grant Git trust only to the exact workflow workspace for the one archive
command.

#### Scenario: Linux builds its x86_64 release asset

- **WHEN** the GitHub Linux release job builds the native asset
- **THEN** it runs on the declared `ubuntu-24.04` runner in the pinned release
  image
- **AND** the asset is named for the declared `linux-x86_64` release platform.

#### Scenario: A required runner is unavailable

- **WHEN** the GitHub workflow cannot start a job on its declared runner
- **THEN** publication is blocked before a run is treated as accepted
- **AND** a pending job is not reported as verification success.

#### Scenario: A GitHub release container reads the checked-out tag

- **WHEN** the Linux container user does not own `GITHUB_WORKSPACE`
- **THEN** the archive command trusts that exact workspace for that invocation
- **AND** no global, repository-local, system, or wildcard safe-directory rule
  is created
- **AND** the canonical `/workspace` source materialization continues.

### Requirement: Link checks run offline in the local check and GitHub

The repository's documentation link check SHALL make no network request. The
local check and every GitHub job that runs the governance check SHALL run the
same link check with the same configuration: it checks the links of the tracked
Markdown that the governance check selects, outside archived OpenSpec changes,
to local files and their anchors, and SHALL NOT fetch an external URL. No
option, job or configuration SHALL select a second link-check mode.

#### Scenario: A GitHub job and the local check run one link check

- **WHEN** a GitHub job or the repository's local check runs the governance check
- **THEN** each SHALL run the same offline link check with the same configuration
- **AND** no command line SHALL select another link-check mode

#### Scenario: A local link or anchor is broken

- **WHEN** a tracked Markdown file that the governance check selects links to a
  local file or anchor that does not exist
- **THEN** the link check SHALL fail in the GitHub job and in the local check

#### Scenario: An external host answers an error

- **WHEN** an external URL in the tracked Markdown answers 503 or 504, or cannot
  be reached
- **THEN** the link check result SHALL be unchanged, because no request is sent

### Requirement: Product release metadata is provider-neutral

The release metadata validator SHALL derive product version, Changelog, and tag
state only from the exact local checkout. Publication-provider selection,
transport identity, and peer-local Release records SHALL remain outside that
product semantic.

#### Scenario: GitHub validates the same source object

- **WHEN** the GitHub workflow runs release metadata validation
- **THEN** it invokes the provider-free command and observes its result
- **AND** the command accepts only the release metadata options and no provider
  flag, provider tag namespace, or compatibility alias.

### Requirement: Release signing preserves the caller's key path

Release signing MUST use a complete caller-provided private-key file without
copying it. It MAY create one process-scoped private copy only to restore a
missing terminal newline. Tests MUST model both contracts.

#### Scenario: GitHub signs release assets

- **WHEN** GitHub assembles one release asset set
- **THEN** the protected environment supplies an existing private-key path
- **AND** repository code preserves a complete key's path and security metadata
- **AND** OpenSSH signs and independently verifies the checksum inventory.

#### Scenario: The signing input is unsafe

- **WHEN** the path is absent, a symbolic link, or the trust input is empty
- **THEN** release assembly fails closed before publication.

#### Scenario: The provider supplies a complete key

- **WHEN** the private-key file ends with a terminal newline
- **THEN** OpenSSH receives that exact file path
- **AND** no temporary private-key copy is created.

#### Scenario: A file variable omits its terminal newline

- **WHEN** a valid private-key file lacks its terminal newline
- **THEN** signing uses one process-scoped `0600` normalized copy
- **AND** removes the copy after signing.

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
