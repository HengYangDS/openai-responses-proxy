## ADDED Requirements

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

## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Dual-Forge releases project one complete signed bundle

**Reason**: The repository declares GitHub as its one publication peer, so there
is no second Forge for a dual-Forge parity statement to be about. The obligation
is restated in "Every declared peer carries one complete signed bundle", which
holds for one peer and admits a second without rewriting the rule.

**Migration**: Read the one peer's release inventory against the platform SSOT,
the release asset trust and the tag's passed Verify run. Adding a peer to
`.ethos/release.toml` restores the cross-peer parity scenario.

### Requirement: GitLab publication preserves credential semantics

**Reason**: The GitLab publication adapter and the credential kinds it served
(`CI_JOB_TOKEN`, the product-scoped private-token variable, and the host's `glab`
login) are removed with the peer. No code reads those sources, so the
requirement has no implementation left to describe.

**Migration**: None. GitHub publication reads its tag and asset trust from the
environment and its API access from the host's `gh` login.

### Requirement: Forge publication is restartable without duplicate remote state

**Reason**: The obligation itself is unchanged. It is restated as "Publication
retries reuse one immutable remote release" because three of its scenarios named
the GitLab adapter that no longer exists, and a modified requirement must keep
its scenario identities, so the peer-generic statement is added under its own
name.

**Migration**: None; the declared peer's adapter keeps the same idempotent
behavior.

### Requirement: Publication starts from the tag's verified hosted evidence

**Reason**: The obligation is unchanged. It is restated as "Publication starts
from the declared peer's verified tag evidence" because one of its scenarios
described the GitLab push pipeline, which the repository no longer runs, and a
modified requirement cannot drop a scenario identity.

**Migration**: None; GitHub publication still waits for the tag's own Verify run
and still reads its records once.
