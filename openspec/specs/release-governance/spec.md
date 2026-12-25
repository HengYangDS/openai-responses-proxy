# release-governance Specification

## Purpose

Define the provider-neutral validation, product identity, release construction,
and independent publication contract from reviewed source through installation
authority.

## Requirements

### Requirement: Validation follows authorization and lifecycle state

The repository SHALL expose one provider-neutral CI graph for the checks that
each declared peer actually schedules. The repository declares one publication
peer; an obligation stated for several peers binds the declared set, and a
second peer joins it only when declared.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** Developer and Maintainer authorization,
  guarded ref admission, publication, and parity SHALL remain in their existing
  repository-lifecycle owners rather than being redeclared as unconsumed CI
  fields. Every declared peer SHALL project the same required proof nodes from the
  CI graph. A provider projection MAY omit only a native platform whose runner
  capability is explicitly unavailable; that omission SHALL remain visible and
  SHALL NOT be interpreted as product-level platform evidence.

Each supported Python version SHALL have an independently observable test node.
Independent nodes SHALL be schedulable in parallel and one failed version or
platform SHALL be identifiable without inspecting a combined multi-version
job. A Forge SHALL NOT collapse source governance, quality, the supported
Python matrix, native product acceptance, or publication into one aggregate
verification node.

#### Scenario: Ordinary test in an untagged checkout

- **WHEN** the product test suite validates repository metadata outside a
  review or tag pipeline
- **THEN** it SHALL use ordinary provider-neutral validation
- **AND** it SHALL NOT assume that the current release tag is absent.

#### Scenario: Reviewed source change

- **WHEN** an MR or PR evaluates a proposed product commit
- **THEN** source governance, quality, each supported Python minor, and every
  available native-platform proof SHALL be separate visible nodes
- **AND** the nodes SHALL bind to the exact proposed product commit
- **AND** a proposal branch push SHALL NOT run a duplicate complete proof.

#### Scenario: Proposal changes after review failure

- **WHEN** a Developer pushes a new commit to a proposal with an open MR or PR
- **THEN** the review event SHALL evaluate the new exact head SHA
- **AND** no success attached only to the previous head SHALL satisfy it
- **AND** the ordinary proposal push SHALL NOT create a duplicate complete
  branch pipeline for that same lifecycle context.

#### Scenario: Developer admission to dev

- **WHEN** an exact proposal head has complete review proof on a declared peer
- **THEN** the repository lifecycle owner SHALL require the reviewed head to
  descend from the current exact `dev` head
- **AND** that owner SHALL advance `dev` only by guarded fast-forward
- **AND** the absorbed proposal ref SHALL be deleted after successful admission
- **AND** squash, rebase, merge-commit, or provider-authored replacement objects
  SHALL NOT be accepted as the reviewed product commit.

#### Scenario: Maintainer admission to dev

- **WHEN** a Maintainer fast-forwards a locally proven commit directly to `dev`
- **THEN** the `dev` pipeline SHALL execute complete product proof for the
  admitted exact commit
- **AND** failed admission SHALL block promotion and be repaired by a new
  forward commit rather than history rewrite.

#### Scenario: Accepted branch projection

- **WHEN** a reviewed commit is absorbed into `dev`
- **THEN** the branch pipeline SHALL confirm exact accepted-source identity and
  release metadata
- **AND** it SHALL execute the declared accepted-branch proof without consulting
  an undeclared cross-pipeline cache.

#### Scenario: Promotion from dev to main

- **WHEN** a Maintainer opens or updates a `dev` to `main` MR or PR
- **THEN** the promotion proof SHALL bind the exact `dev` head and exact `main`
  base
- **AND** it SHALL require `main` to be an ancestor of `dev`
- **AND** it SHALL require current accepted `dev` proof and release readiness
- **AND** the repository lifecycle owner SHALL advance `main` only by guarded
  fast-forward of the reviewed `dev` commit.

#### Scenario: Promotion head or base changes

- **WHEN** `dev` changes while promotion is open, or the exact `main` base
  changes before admission
- **THEN** the previous promotion proof SHALL become stale
- **AND** the new head/base pair SHALL be evaluated before `main` changes.

#### Scenario: Accepted main projection

- **WHEN** the reviewed `dev` commit is admitted to `main`
- **THEN** the branch pipeline SHALL confirm source identity and release
  metadata for the exact accepted commit
- **AND** the repository lifecycle owner SHALL retain responsibility for the
  guarded ref transition and promotion authorization.

#### Scenario: Direct main mutation

- **WHEN** an actor attempts to update `main` without current promotion proof
- **THEN** the normal lifecycle SHALL reject the transition
- **AND** an emergency exception SHALL require explicit auditable break-glass
  authorization and the complete missing proof rather than an implicit
  Maintainer bypass.

#### Scenario: Pre-tag preparation

- **WHEN** the release owner prepares a new immutable tag
- **THEN** `--prepare-release` SHALL require the current version tag to be
  absent.

#### Scenario: Tagged release checkout

- **WHEN** a Forge verification projection evaluates an existing release tag
- **THEN** it SHALL verify the exact annotated tag and source identity
- **AND** it SHALL build or consume every supported native platform asset
- **AND** the release owner SHALL pass the resulting complete pre-signed bundle
  to the selected provider adapter
- **AND** that adapter SHALL verify its provider-local publication and
  re-downloaded bytes
- **AND** neither the projection nor the adapter SHALL substitute a successful
  peer pipeline for provider-local publication proof.

#### Scenario: Dual-Forge admission race

- **WHEN** more than one declared peer is prepared to advance an accepted ref
- **THEN** each update SHALL compare the observed target head and fast-forward
  the same product commit
- **AND** a transport failure MAY retry the unchanged object
- **AND** a genuine target advance SHALL invalidate stale proof and block
  publication until a new common product commit is proven.

#### Scenario: Reduced authority topology

- **WHEN** the repository declares one peer or has no remote
- **THEN** the same lifecycle invariants SHALL apply to the available authority
  planes
- **AND** the result SHALL state its exact local or one-Forge scope
- **AND** it SHALL NOT claim evidence from a peer that published nothing.

#### Scenario: Forge verifies the product tag

- **WHEN** a Forge tag pipeline verifies the published product object
- **THEN** it SHALL supply only the repository, exact tag, and external trust
  anchor
- **AND** it SHALL NOT add a Forge identity to the verifier grammar.

#### Scenario: Platform runner is unavailable on one Forge

- **WHEN** a selected Forge has no admitted runner for a supported native
  platform
- **THEN** its projection SHALL expose that capability gap in the declarative
  topology
- **AND** another declared peer's native-platform proof MAY establish product
  support
- **AND** the selected provider adapter SHALL still verify the complete
  immutable bundle before claiming provider-local publication.

### Requirement: CI projects the complete repository quality contract

The repository SHALL own one explicit quality graph whose concerns cover every
tracked carrier and whose commands are composed once in repository-owned Nox
sessions.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** Local development, repository hooks, and every declared peer SHALL
  invoke those sessions as projections rather than duplicate their command
  bodies. CUE SHALL own each declared peer's projection, allowing only
  runner-native setup and capability-specific platform differences. A green
  subset, repeated equivalent jobs, or success on one Forge SHALL NOT be
  represented as complete repository quality.

#### Scenario: A proposal revision is pushed

- **WHEN** the declared peer receives a new proposal commit
- **THEN** source governance, Python quality, each supported Python runtime, and applicable platform/release checks execute for that exact commit
- **AND** a previous green commit cannot satisfy the revised proposal.

#### Scenario: A maintainer advances an accepted branch

- **WHEN** `dev` or `main` advances by an authorized maintainer path
- **THEN** the same repository-owned graph executes for the resulting exact commit
- **AND** direct fast-forward authority does not bypass product proof.

#### Scenario: Forge projections are compared

- **WHEN** repository governance renders or validates the CI projection of every declared peer
- **THEN** every projection contains the same named semantic gates and consumes the same Nox owners
- **AND** provider YAML contains no independent quality-policy implementation.

#### Scenario: A tag is evaluated

- **WHEN** an annotated release tag is proposed
- **THEN** the tag pipeline proves source identity, the complete quality graph, supported runtimes, native assets, and release metadata for the tagged commit
- **AND** no branch result or another peer's result substitutes for the tag's own evidence.

#### Scenario: Python quality is evaluated

- **WHEN** repository Python is admitted
- **THEN** formatting, correctness, modernization, imports, typing, naming, exceptions, logging, subprocess safety, security-sensitive execution, pytest idioms, complexity, and performance-smell rules SHALL be evaluated
- **AND** type diagnostics and warnings SHALL fail the gate
- **AND** source or test suppressions SHALL NOT be used to satisfy newly admitted rules.

#### Scenario: Non-Python carriers are evaluated

- **WHEN** repository quality executes
- **THEN** TOML, YAML, JSON/schema, Markdown, prose, links, workflow syntax, secrets, OpenSpec, generated projections, semantic names, commit subjects, decision records, dependency direction, dependency hygiene, package build, installed artifact behavior, and text-byte invariants SHALL each have an explicit owner or an explicit product-irrelevance decision
- **AND** each admitted concern SHALL run over its complete declared inventory.

#### Scenario: A stricter rule is proposed

- **WHEN** a rule family or threshold is added or tightened
- **THEN** its defect class, scope, false-positive cost, remediation, and review condition SHALL be declared
- **AND** existing findings SHALL be repaired or the rule SHALL remain visibly pending
- **AND** copying another repository's number or configuration SHALL NOT itself establish suitability.

### Requirement: Product semantics have one minimal implementation

Every authoritative fact and effect SHALL have one semantic owner. Modules,
commands, adapters, policies, projections, and compatibility surfaces SHALL be
retained only when they carry unique product value. Shared abstractions SHALL
correspond to a stable variation axis rather than textual similarity.

#### Scenario: Parallel or redundant implementation is found

- **WHEN** two carriers own the same fact or behavior, or one carrier has no
  current consumer
- **THEN** the terminal disposition SHALL be absorb, precise rename, semantic
  split, or deletion
- **AND** a forwarding facade, copied policy, negative blocklist, or dormant
  compatibility path SHALL NOT remain after callers migrate.

#### Scenario: Shared abstraction is proposed

- **WHEN** common behavior appears in multiple places
- **THEN** extraction SHALL require a demonstrated stable invariant and real
  consumers
- **AND** dependency direction and public surface SHALL remain narrower after
  extraction
- **AND** no abstraction SHALL be introduced solely to reduce line similarity.

### Requirement: Performance claims are reproducible and budgeted

The product SHALL publish deterministic local benchmarks and reviewed budgets
for request-path overhead, startup readiness and handoff control. Performance
acceptance SHALL use machine-readable repeated measurements isolated from
third-party network latency. A passing functional suite SHALL NOT be described as performance
optimization evidence.

#### Scenario: Proxy data path is measured

- **WHEN** performance acceptance runs
- **THEN** startup readiness, non-streaming overhead, streaming first-event
  overhead, sustained forwarding, large-payload memory, route resolution, and
  protocol transformation SHALL be measured over declared payload sizes
- **AND** results SHALL include repeated samples and percentile or distribution
  evidence
- **AND** the benchmark upstream SHALL be deterministic and local.

#### Scenario: Performance regresses

- **WHEN** a measured metric exceeds its reviewed budget
- **THEN** the gate SHALL fail with the exact metric and comparison
- **AND** profiling SHALL identify the bottleneck before implementation changes
- **AND** correctness, security, portability, and lifecycle guarantees SHALL not
  be weakened to recover the number.

#### Scenario: Startup readiness is measured on the packaged product

- **WHEN** performance acceptance measures startup readiness
- **THEN** it SHALL launch the native candidate's listener from one private
  installed generation, as the product's supervisor starts it, and time it from
  process creation through the first complete successful health response
- **AND** identity checks and teardown SHALL stay outside the measured interval,
  and every launched process SHALL be proven gone before the result counts.
- **AND** each measured run SHALL name the committed payload identity and the
  executable SHA-256 that its samples launched, and verification SHALL refuse a
  run that names another payload or none.

### Requirement: Hosted evidence has one composition boundary

Each provider adapter SHALL validate its Forge-specific required jobs before
returning hosted evidence. The publication orchestrator SHALL normalize that
validated evidence into one closed provider-neutral evaluator schema; the
evaluator SHALL reject unknown fields rather than accept parallel provider
shapes.

#### Scenario: Adapter-shaped evidence reaches the evaluator

- **WHEN** the declared peer's adapter has validated its complete required-job set
- **THEN** the orchestrator passes only the canonical CI identity fields to the evaluator
- **AND** the resulting evidence preserves the provider adapter's successful verdict
- **AND** unknown evaluator fields still fail closed.

### Requirement: Accepted corrections advance through immutable SemVer releases

Accepted source that is absent from the latest published release SHALL receive
a new Semantic Versioning identity and immutable signed tag. `VERSION` SHALL
remain the sole version authority, `CHANGELOG.md` SHALL record the forward
release history, and previously published provenance SHALL NOT be rewritten.

#### Scenario: Backward-compatible defect correction is ready for release

- **WHEN** accepted source corrects a defect without changing the public
  compatibility contract and is absent from the latest published release
- **THEN** the release owner SHALL advance the patch version
- **AND** the new signed tag and release bundle SHALL bind that exact accepted
  source.

#### Scenario: Earlier release provenance already exists

- **WHEN** a correction follows an existing published version
- **THEN** the correction SHALL use a later SemVer identity
- **AND** the earlier tag, release record, and assets SHALL remain unchanged.

### Requirement: One declared release age fills every resolver

The repository SHALL declare its release age once, in whole hours, as the release-age setting of its tracked tool
configuration. Its fix command SHALL fill the dependency proposal policy's age and each package manager's own age
setting from that declaration, and its check SHALL fail while one of them differs or a setting this
specification does not admit holds or admits releases. A lock that a package manager checks against its age SHALL be refreshed in the change that changes
the age.

#### Scenario: The declared age changes

- **WHEN** the declared age changes and the fix command runs
- **THEN** the proposal policy's root age and uv's setting SHALL hold that number of hours, and npm's setting the
  whole days that cover it
- **AND** the security-fix rule's age SHALL stay zero
- **AND** the check SHALL pass, and a second run of the fix command SHALL write nothing.

#### Scenario: The declared age is zero

- **WHEN** the declared age is zero and the fix command runs
- **THEN** the proposal policy SHALL hold zero hours, and uv's and npm's settings SHALL hold no age.

#### Scenario: A filled age is edited

- **WHEN** a resolver's setting holds another age than the declaration gives
- **THEN** the check SHALL fail, naming that file and the fix command.

#### Scenario: The declaration is not whole hours

- **WHEN** the declaration is absent or written in another unit
- **THEN** the fix command and the check SHALL both refuse, naming the declaration
- **AND** no resolver's file SHALL be written.

#### Scenario: The age changes and a lock is checked against it

- **WHEN** the declared age changes
- **THEN** the same change SHALL carry uv's refreshed lock
- **AND** a package that only the lock pins and that is younger than the age SHALL give way to the newest release
  that has passed it
- **AND** a release that the manifest pins exactly and that is younger than the age SHALL NOT be taken by the
  refresh until it has aged or is exempted as a security fix.

#### Scenario: Another age rule is written

- **WHEN** a package manager's configuration holds another setting that holds or admits releases, other than uv's
  per-package exemption for a security fix
- **THEN** the check SHALL fail, naming the file and the setting.

### Requirement: The repository selects the package manager of its Node tools

The repository's tracked tool configuration SHALL select the npm that installs and audits its locked Node tools, at
an exact version locked by integrity, and every hosted job that installs those tools SHALL run that npm, not the one
that the Node runtime bundles. The Node tools themselves SHALL stay owned by the repository's npm manifest and lock.

#### Scenario: A hosted job installs the Node tools

- **WHEN** a job of either Forge installs and audits the locked Node tools
- **THEN** the npm that runs SHALL be the version that the tool configuration selects

#### Scenario: The package manager is selected

- **WHEN** the tool configuration selects npm
- **THEN** it SHALL name one exact version with an integrity-locked entry, and no Node tool of the repository SHALL be
  selected through the tool configuration instead of the npm lock

#### Scenario: Another npm is on PATH

- **WHEN** the repository's checks run and the npm on PATH is not the version that the tool configuration selects
- **THEN** they SHALL fail before any Node tool runs, naming both versions

### Requirement: Changelog is a release-history contract

`CHANGELOG.md` SHALL follow Keep a Changelog, versioned by Semantic Versioning: one leading `Unreleased` section,
canonical categories, and descending SemVer releases. Within the
selected checkout's `VERSION` horizon, product tags and released sections SHALL correspond one-to-one, except for the
current prepared release. Publication SHALL bind the exact tag, `VERSION`, first released section, and `HEAD`.

#### Scenario: Development continues between releases

- **WHEN** `VERSION` advances beyond the latest product tag
- **THEN** user-visible work SHALL remain under `Unreleased`
- **AND** ordinary development SHALL NOT manufacture dated release history.

#### Scenario: Unreleased work claims a release date

- **WHEN** the `Unreleased` heading carries a date
- **THEN** changelog validation SHALL fail before release preparation or
  admission.

#### Scenario: Release history and Git disagree

- **WHEN** a product tag within the selected release horizon lacks a released section, a historical released
  section lacks its tag, or the selected tag differs from `VERSION`, the first
  released section, or `HEAD`
- **THEN** release admission SHALL fail before construction or publication.

#### Scenario: A release commit is prepared before its tag

- **WHEN** the current untagged `VERSION` has a dated release section
- **THEN** it SHALL be the only untagged released section and the first section
  after `Unreleased`
- **AND** every older released section SHALL already correspond to a product tag.

#### Scenario: A historical checkout retains newer tags

- **WHEN** a shared clone contains product tags newer than the selected
  checkout's `VERSION`
- **THEN** provenance validation SHALL compare tags no newer than that `VERSION`,
  independently of commit ancestry
- **AND** a missing historical tag SHALL still fail validation
- **AND** release preparation SHALL refuse an existing same-name tag even when
  its target is outside the selected checkout's ancestry.

### Requirement: One CI model covers every integration path

CUE SHALL own the CI definition of every declared peer: one shared contract for
the Python matrix, the verification sessions and the tool supply, and each peer's
jobs, dependencies and triggers. Every declared peer's CI file SHALL be a
checked projection of it. Proposal review, proposal update, `dev`, `main`, and
tag events SHALL each run their required graph for the exact revision.

#### Scenario: A developer updates a proposal

- **WHEN** the proposal review SHA changes
- **THEN** the required review graph runs for that exact SHA
- **AND** successful merge deletes the unprotected proposal branch.

#### Scenario: A maintainer fast-forwards an admitted commit

- **WHEN** an admitted commit reaches `dev` or `main`
- **THEN** the accepted-branch event runs its required graph for that exact
  revision
- **AND** on `dev`, the governance job fails a Forge file that differs from its
  CUE projection, without changing any file.

#### Scenario: A required branch job is skipped

- **WHEN** a `dev` or `main` review or accepted-branch event lacks any job
  required for that event, including a skipped or cancelled job
- **THEN** its stable branch admission check SHALL fail for the exact revision
- **AND** tag, release, and manual verification events SHALL NOT emit that
  required branch check.

#### Scenario: Compatibility consumes a workflow-built candidate

- **WHEN** a workflow verifies upgrade and rollback from a signed published
  predecessor
- **THEN** it consumes the same workflow's native platform asset after checking
  its selected version, platform, complete checksums and internal manifest
- **AND** missing or mismatched candidate input fails without a source rebuild
- **AND** published-release signature admission remains independently required.

### Requirement: Publication closes source, Forge, and branch state

A release SHALL create one signed local commit and annotated tag object, project
those exact objects independently to every declared peer, and publish complete
matching asset inventories. Declared peers MAY supply different native runner
sets, but each projection SHALL state the facts it proves and SHALL NOT relabel
another platform's evidence.

#### Scenario: A release is complete

- **WHEN** every declared peer's publication and installed-product acceptance pass
- **THEN** local and remote `main` and `dev` identify the accepted object
- **AND** each declared peer's release is published, not a draft, with the
  complete asset inventory.

### Requirement: One dependency proposal policy

The repository SHALL keep one Forge-neutral dependency proposal policy that
reads every pinned input from its authored manifest, lock or CUE declaration,
never from a Forge projection. A maintenance run SHALL compute candidates
against one selected Forge, and publication SHALL give the other Forge the same
signed object. The policy SHALL declare its options with the types Renovate's
configuration schema declares.

#### Scenario: A pinned input has a newer stable release

- **WHEN** a maintenance run calculates candidates
- **THEN** exactly one rule of the one policy reads every pinned input
- **AND** the run proposes at most one update branch at a time against `dev`.

#### Scenario: A second updater is configured

- **WHEN** a Dependabot configuration, a Forge-discovered Renovate
  configuration, or a Forge job that runs an updater appears
- **THEN** repository tests SHALL fail
- **AND** neither Forge can open a competing update for the same change.

#### Scenario: An option has the wrong type

- **WHEN** the policy gives a non-boolean value to `ignoreUnstable`,
  `osvVulnerabilityAlerts`, `automerge`, `platformAutomerge`, the security rule's
  `automerge`, a package rule's `enabled` or `automerge`, or the dependency
  dashboard's `enabled` flag
- **THEN** repository tests SHALL fail.

### Requirement: Dependency updates follow release age and kind

The policy SHALL declare one release age, in hours, for every update it
proposes; only a security fix or an exempt pin skips it. Only minor and patch updates of stable
dependencies MAY merge automatically; toolchains, Actions, images, pre-1.0 and
major versions SHALL need deliberate admission.

Every Change SHALL read its declared supply inputs before it is archived and
move each pin to its
newest admitted stable release under the rules above, and refresh uv's and npm's
locks at the release age.

#### Scenario: The release age changes

- **WHEN** the release age is raised or lowered
- **THEN** one value of the policy changes, written as a whole number of hours,
  and every proposed update follows it
- **AND** repository tests SHALL fail while another rule, a preset, a schedule
  or a package manager's own setting holds or admits releases by another rule
- **AND** they SHALL fail while the security rule is disabled, scheduled, or
  without its advisory source.

#### Scenario: A release is younger than the release age

- **WHEN** the release age is above zero and the newest stable release of a
  pinned input is younger than it, and no advisory names the pinned release
- **THEN** the policy proposes the newest release that has passed the age, or
  none
- **AND** a release whose registry publishes no time stays held, so a refresh
  that takes it first reads its age from the publisher's release record.

#### Scenario: A package is locked only as a transitive dependency

- **WHEN** a package is pinned only by a lock, as a dependency of a declared one
- **THEN** the policy proposes no update for it, and a lock refresh moves it
- **AND** that refresh SHALL apply the declared release age itself.

#### Scenario: A security fix is published

- **WHEN** an advisory affects a locked version
- **THEN** its fixed release is proposed without the release age and ahead of
  queued proposals
- **AND** admission still requires signatures, the current-commit tests and the
  Change's approval.

#### Scenario: A major or pre-1.0 update is available

- **WHEN** a candidate is a major version, a pre-1.0 release, a toolchain, an
  Action or an image
- **THEN** the policy does not merge it automatically
- **AND** a Work Lane admits it with its own evidence.

#### Scenario: A Change reaches its close

- **WHEN** a Change's implementation is complete and its lane is about to
  archive it
- **THEN** its lane reads every declared supply input and each input's newest
  stable release, and moves each pin to its newest stable release that has
  passed the release age or that its exemption admits, under the rules on kind
  above
- **AND** it refreshes uv's and npm's locks in the repository's environment,
  which is what makes each read its declared age, and reads the diff for
  removals as well as moves
- **AND** the refresh SHALL NOT lower a version that a previous change admitted
  younger than the age, such as a security fix
- **AND** a lock-only pre-1.0 or major move SHALL be admitted by the change's
  own evidence
- **AND** it SHALL record the reading it acted on in `docs/evidence/supply-reading.json`, which names every
  declared pin, its version and its release time, and the age it applied
- **AND** the archived head carries those moves, so its proof covers them
- **AND** a newer release still inside the age stays where it is and the next
  Change's refresh reads it again.

#### Scenario: A datasource dates a release by a day

- **WHEN** the datasource that the policy selects for a pinned input reports a release's publication as a date
  without a time, so that its age would run from the start of that day
- **THEN** the policy SHALL read that release's age from its publisher's release record, which states the
  publication time
- **AND** a repository check SHALL fail while a pinned input's datasource dates a release by a day and the policy
  holds no rule that reads it from the publisher.

#### Scenario: A Change closes without a current reading

- **WHEN** a Change's creation is later than the recorded supply reading, or the reading names another version of a
  declared pin, records a move it did not apply, or holds another age than the declaration gives
- **THEN** a repository check SHALL fail, naming the reading's path and `mise run supply`
- **AND** the Change SHALL NOT archive until the reading is rewritten and every move it reports is applied.

#### Scenario: A pin's admitted release cannot run

- **WHEN** a declared pin's newest release past the release age cannot run where the repository's own jobs run, and
  the platform that would run it is stated in the repository's one hold declaration for that pin
- **THEN** the reading SHALL record the pin as held, with the admitted release and the reason, and report no due
  move for it
- **AND** a repository check SHALL fail while a hold names no declared pin, or carries no reason, or the
  recorded reading does not name it.

### Requirement: The changelog preamble names no format version

`CHANGELOG.md`'s preamble SHALL carry the sentence shared by every governed repository, with any line wrapping:
"The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow
[Semantic Versioning](https://semver.org/)." It SHALL carry no version number and no link below either site's root.

#### Scenario: The preamble names a version

- **WHEN** the preamble carries a link below `keepachangelog.com/` or `semver.org/`, a dotted version number, or a
  number written after the name of Keep a Changelog, Semantic Versioning or SemVer
- **THEN** changelog validation SHALL fail before release preparation or admission, quoting what it found.

#### Scenario: The preamble omits the shared sentence

- **WHEN** the preamble does not carry the shared sentence, even if it names both conventions in other words
- **THEN** changelog validation SHALL fail before release preparation or admission, quoting the sentence it needs.

#### Scenario: The sentence wraps differently

- **WHEN** the preamble carries the shared sentence broken across lines at other spaces
- **THEN** changelog validation SHALL accept it.

### Requirement: A Change's local checks do not repeat its proof

The repository's guides SHALL have a Change run the governance session before its full proof, and SHALL NOT have any
other local command run the proof's static-quality, coverage or test sessions for that head.

#### Scenario: A Change is ready for its proof

- **WHEN** a Change's head has passed the governance session and, if the Change edits the dependency proposal policy
  or an input it reads, the dependency-policy tasks
- **THEN** the guides SHALL direct its full proof to be queued
- **AND** they SHALL NOT direct the whole-tree check to run for that head.

#### Scenario: A check before the proof fails

- **WHEN** the governance session or a required dependency-policy task fails on a Change's head
- **THEN** the guides SHALL NOT direct a full proof to be queued for that head.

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

### Requirement: Every declared peer carries one complete signed bundle

Each declared publication peer SHALL publish and re-download the one complete
signed release bundle of a tag, verify it against the release asset trust, and
report the same trust-anchor digest. Provider adapters SHALL only transport and
verify that bundle; none SHALL build, repackage, or sign an asset.

#### Scenario: The declared peer publishes the complete inventory

- **WHEN** the declared peer publishes a release tag
- **THEN** its release SHALL contain every archive and manifest named by the
  supported platform SSOT plus `SHA256SUMS` and `SHA256SUMS.sig`
- **AND** every digest SHALL verify against the release asset trust
- **AND** its release SHALL report the product trust-anchor digest.

#### Scenario: Several peers are declared

- **WHEN** the repository declares more than one publication peer
- **THEN** parity SHALL require equal complete inventories, bytes, checksum
  manifest, signature, and trust-anchor digest across them
- **AND** the result SHALL NOT claim parity with a peer that published nothing.

#### Scenario: A peer omits, changes, or re-signs a file

- **WHEN** a declared peer omits a platform, changes any file, regenerates a
  different checksum inventory, re-signs with a different identity, or reports
  a different trust anchor
- **THEN** publication SHALL fail closed
- **AND** the incomplete release SHALL NOT be installation authority.

#### Scenario: Provider publishes the canonical bundle

- **WHEN** a provider adapter publishes a release
- **THEN** it SHALL consume the canonical pre-signed bundle without rebuilding
  or re-signing any file
- **AND** the re-downloaded result SHALL match that bundle byte for byte.

#### Scenario: Physical build execution

- **WHEN** native assets are built on different platform executors or one
  executor is hosted by a declared peer
- **THEN** runner placement SHALL NOT make that peer a product authority
- **AND** no Forge publication adapter SHALL build, repackage, or sign assets.

#### Scenario: Release source is verified

- **WHEN** publication verifies an annotated release tag against an expected
  commit in an attached branch checkout
- **THEN** the tag object and dereferenced commit SHALL be validated exactly
- **AND** the symbolic ref, `HEAD`, index, and worktree SHALL remain unchanged.

#### Scenario: Release source identity differs

- **WHEN** the tag is absent, is not annotated, or resolves to a commit other
  than the expected commit
- **THEN** publication SHALL fail closed before provider I/O
- **AND** the caller checkout SHALL remain unchanged.

#### Scenario: The only declared peer is unavailable

- **WHEN** the repository declares one peer and that peer cannot be reached
- **THEN** publication SHALL stop and state that no peer published
- **AND** the result SHALL NOT present the attempt as a complete publication.

### Requirement: Publication retries reuse one immutable remote release

A publication adapter SHALL treat an existing immutable release and its exact
asset bytes on the declared peer as reusable state. A retry SHALL upload only
missing assets, SHALL reject differing existing bytes or release identity, and
SHALL preserve bounded provider diagnostics when transport or API validation
fails.

#### Scenario: Retry after complete publication

- **WHEN** the exact tag, release identity, and complete signed asset bundle
  already exist on the declared peer
- **THEN** publication SHALL verify the existing records without uploading a
  second asset record
- **AND** it SHALL report the publication as matched.

#### Scenario: Retry after partial asset upload

- **WHEN** some exact assets exist but no release record has been created
- **THEN** publication SHALL reuse byte-identical assets
- **AND** it SHALL upload only missing assets before creating the release.

#### Scenario: Existing remote state differs

- **WHEN** an existing asset byte sequence or release identity differs from the
  requested immutable publication
- **THEN** publication SHALL fail closed without replacing that state.

#### Scenario: The peer rejects a request

- **WHEN** the declared peer returns an unsuccessful HTTP response
- **THEN** the failure SHALL identify the HTTP status and bounded provider
  response detail without exposing credentials.

### Requirement: Publication starts from the declared peer's verified tag evidence

A publication SHALL write nothing to the declared peer until that peer's own tag
CI for the exact release commit has completed every declared required job
successfully, and SHALL publish only a bundle of the tag's version that verifies
against the release asset trust. Bundle acquisition SHALL expose a bundle only
from the one successful tag run of the commit, after it verifies. These checks
SHALL read the tag's CI records once and SHALL NOT wait for a running CI.

#### Scenario: The GitHub tag run has not passed

- **WHEN** the GitHub Verify run for the tag and commit is missing, ambiguous or
  still running, or a declared required job did not succeed
- **THEN** GitHub publication SHALL fail before it creates a release or uploads
  an asset
- **AND** bundle acquisition SHALL fail without creating its output directory
- **AND** each SHALL have read the tag's runs once.

#### Scenario: The bundle is of another version

- **WHEN** a publication or bundle acquisition for tag `v<VERSION>` meets a
  signed bundle of another version
- **THEN** it SHALL fail before it writes anything to a Forge or exposes an
  output directory.

#### Scenario: The signed bundle is acquired

- **WHEN** the tag run passed and the output path does not exist
- **THEN** bundle acquisition SHALL download that run's release bundle, verify
  its signed checksum set with the release asset trust, and only then expose it
  at the output path
- **AND** a bundle that fails download or verification SHALL leave no output
  directory
- **AND** an existing output path, including one that appears during
  acquisition, SHALL fail without being changed.

### Requirement: A release-age exemption is declared by name

The tracked tool configuration's own exemption list SHALL be the one declaration of the pins that skip the release
age for any release, and it SHALL name ETHOS alone; a security fix keeps its own exemption. The supply reading SHALL
follow that list and record the names it applied, and a repository check SHALL fail while the list names another set
or the recorded names differ from it.

#### Scenario: An exempt pin has a new stable release

- **WHEN** the exemption list names a pin and its publisher releases a stable version
- **THEN** the supply reading SHALL admit that release from its publication, whatever the declared age
- **AND** every pin that the list does not name SHALL stay held for the declared age.

#### Scenario: A pre-release is pinned when its stable release appears

- **WHEN** a pin names a pre-release and the stable release of the same version is admitted
- **THEN** the supply reading SHALL name the stable release as the pin's move.
