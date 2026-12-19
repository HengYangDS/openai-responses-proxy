## REMOVED Requirements

### Requirement: Verification has one repository-owned owner

**Reason**: Its two GitLab scenarios described a pipeline the repository no longer
runs. The obligation is restated as "Repository verification has one owner" for
the declared GitHub workflow.

**Migration**: None. The remaining scenarios move to the restated requirement.

### Requirement: Hosted product-tool execution uses the locked product environment

**Reason**: Two of its scenarios named GitLab jobs removed with the peer. The
obligation is restated as "Hosted product tools run in the locked product
environment".

**Migration**: None.

### Requirement: Supply-chain pins are current and reproducible

**Reason**: Its GitLab image and GitLab job scenarios described a projection the
repository no longer keeps; the GitHub Linux release runtime and hosted jobs
carry the same obligation. The obligation is restated as "Supply-chain pins
follow one declaration and stay current".

**Migration**: None.

### Requirement: A patch release has one source identity and independent Forge projections

**Reason**: It stated two optional Forge planes and a GitLab publication
scenario; the repository declares GitHub alone. The obligation is restated as
"A patch release has one source identity and one GitHub projection".

**Migration**: None. A second peer declared in `.ethos/release.toml` extends the
restated requirement.

### Requirement: Publication topology has one declared peer collection

**Reason**: Its scenario named GitLab and GitHub as both available; the
repository declares one peer. The obligation is restated as "Publication
topology declares one peer collection".

**Migration**: None.

### Requirement: Platform-true GitLab evidence

**Reason**: The GitLab runner it constrained is gone with the GitLab peer. The
repository declares one Linux release platform, `linux-x86_64`, on the GitHub
`ubuntu-24.04` runner in `.config/ci/graph/platforms.cue`; the GitHub Linux
release job runs inside the digest-pinned release image and is described by
"Platform runners come from one declaration" and "Forge release projections use
one exact common runtime".

**Migration**: None.

### Requirement: Hosted verification bootstrap is bounded and repository-owned

**Reason**: Its GitLab Linux and macOS bootstrap scenarios described runners the
repository no longer admits. The obligation is restated as "Hosted verification
bootstrap uses locked repository supply" for the GitHub workflow.

**Migration**: None.

### Requirement: Dual-Forge lineage compares exact current identity

**Reason**: With one declared peer, the dual-Forge name claimed a second peer.
The obligation is restated as "Published lineage compares exact current
identity" for the selected peers of the parity audit.

**Migration**: None. `tools.forge.audit` still accepts any valid selected peer
set.

### Requirement: Release publication uses the immutable repository runtime

**Reason**: The GitLab publication job and its immutable container were removed
with the GitLab peer. GitHub publication runs on the host through `gh`; no
repository-configured publication container remains.

**Migration**: None.

### Requirement: Forge runners come from one platform declaration

**Reason**: It named GitHub and GitLab runners on macOS. The obligation is
restated as "Platform runners come from one declaration" for the declared
GitHub peer.

**Migration**: None. `.config/ci/graph/platforms.cue` names each platform's
GitHub runner once.

### Requirement: Forge jobs run on admitted native runners

**Reason**: Its ARM Docker executor scenario described a runner surface the
repository does not declare; the repository's GitHub jobs run on the declared
native runners. The obligation is restated as "GitHub jobs run on declared
native runners".

**Migration**: None.

### Requirement: Link checks need no network

**Reason**: Its wording stated either and both Forges; the repository declares
GitHub alone. The obligation is restated as "Link checks run offline in the
local check and GitHub".

**Migration**: None.

### Requirement: Product release metadata is Forge-neutral

**Reason**: Its scenario name stated either Forge; the obligation applies to the
declared GitHub peer. It is restated as "Product release metadata is
provider-neutral".

**Migration**: None.

### Requirement: Release signing uses the provider's key path

**Reason**: Its scenario named a generic Forge. The obligation is restated as
"Release signing preserves the caller's key path" for the declared GitHub peer.

**Migration**: None.

## ADDED Requirements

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

## MODIFIED Requirements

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
