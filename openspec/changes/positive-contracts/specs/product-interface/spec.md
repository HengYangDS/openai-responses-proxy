## REMOVED Requirements

### Requirement: Local product closure is Forge-free

**Reason**: The requirement described GitLab and GitHub as independent optional
peers and named GitLab in its scenario identities. The repository declares
GitHub as its one publication peer, so the obligation is restated as "Local
product closure has one declared peer".

**Migration**: None. A second peer declared in `.ethos/release.toml` extends the
restated requirement.

## ADDED Requirements

### Requirement: Local product closure has one declared peer

The repository SHALL keep local Git as the sole product source and SHALL declare
GitHub as its one optional publication peer. The selected peer SHALL receive the
exact signed local commit object without changing author, committer, parents,
tree, message, or signature. ETHOS publication SHALL advance remote `dev`,
`main`, and each `proposal/*` ref through its own exact compare-and-swap
request; `candidate/dev` and `work/*` SHALL remain local-only.

#### Scenario: No publication peer is reachable

- **WHEN** a clean accepted checkout has no reachable remote
- **THEN** local verification, packaging, installation, runtime acceptance,
  update, rollback, and uninstall remain executable
- **AND** no hosted publication fact is claimed.

#### Scenario: The declared peer is available

- **WHEN** GitHub is selected for publication
- **THEN** it receives the exact local signed commit OID and tree
- **AND** local verification reads and requires no other peer.

#### Scenario: The declared peer accepts branch publication

- **WHEN** GitHub accepts a branch publication
- **THEN** local and GitHub branch tips are the same commit OID
- **AND** GitHub retains independent authentication, CI, Release, and asset state.

#### Scenario: Source proof is complete

- **WHEN** exact-HEAD repository proof passes and the Change is archived
- **THEN** the governed landing command can atomically advance `candidate/dev`
- **AND** the permission does not authorize direct publication or runtime mutation
- **AND** no alternate integration path is introduced.
