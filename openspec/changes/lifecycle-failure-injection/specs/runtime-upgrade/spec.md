## MODIFIED Requirements

### Requirement: Recovery binds candidate, rollback, and live runtime

Recovery SHALL distinguish no transaction, an unmutated `prepared`
transaction, a `recovery_required` payload transition, and an invalid retained
transaction.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** No transaction SHALL be an idempotent successful no-op. A prepared
  transaction SHALL be closed only when the current generation selection is the
  one its journal records as prior and nothing exists beside its canonical
  journal except what the transaction itself writes before it records
  `materialized`: its transaction root, that root's `rollback` directory, the
  command snapshot whose digest the journal records, and the candidate
  generation's files whose digests the journal lists, each with the stale
  temporary files of its atomic writes. Recovery of a selected mutated projection SHALL require
  one canonical journal, a fully verified current candidate bundle, the exact
  rollback command snapshot, and matching accepting runtime identity.

When a materialized reverse candidate was never selected, recovery SHALL prove
that the current generation selection is exactly the pre-transaction selection,
the installed state is bound to that active generation and release, the command
is owned by that generation's executable, the immutable payload identity is
valid, and the accepting non-draining runtime matches that payload. Only then
may it close the transaction without reading an unused rollback snapshot. It
SHALL preserve the selected payload, command, listener, and service. Any missing
proof or any other selection SHALL fail closed without mutation. Closure of a
prepared transaction SHALL remove only that owned content, and reports
`rolled_back` when a candidate generation existed and `closed` otherwise.
Lifecycle writers are serialized before transaction inspection or
mutation; processes that bypass the product-owned lifecycle boundary are outside
the supported concurrency contract.

Any existing but unverifiable transaction carrier SHALL fail closed without
mutation and identify whether the transaction root or journal is missing, a
symbolic link, the wrong filesystem type, malformed JSON, non-canonical JSON,
an unsupported schema, or invalid under the current schema.

The public recovery result SHALL be exactly one of `not_required`, `closed`,
`finalized`, `rolled_back`, or `purged`. `purged` requires that an interrupted
purge completed its verified payload removal. `finalized` requires the
accepting runtime to match the committed candidate's release, serving payload,
release receipt, and manifest identities. `rolled_back` requires either the
retained rollback identity or exact proof that the prior selected generation
remained terminal; neither outcome may be inferred from process presence alone.

#### Scenario: No transaction exists

- **WHEN** the exact transaction root is absent
- **THEN** recovery succeeds with state `not_required`
- **AND** changes no payload, command, listener, service, or filesystem entry
  other than the lifecycle lock in the state root.

#### Scenario: A prepared transaction contains only its canonical journal

- **WHEN** admission completed but payload mutation never began
- **THEN** recovery removes the transaction root without changing payload,
  command, listener, or supervision
- **AND** reports the transaction as closed.

#### Scenario: A prepared transaction stopped inside its commit

- **WHEN** a prepared transaction's writer stopped after creating the
  transaction root, recording or writing the command snapshot, or writing part
  of the candidate generation
- **AND** the selection is the one the journal records as prior
- **THEN** recovery removes the snapshot, the candidate files and the stale
  temporary files that the journal's digests and names prove, and the
  directories that held only them
- **AND** reports `rolled_back` when a candidate generation existed and
  `closed` otherwise, without changing the selection, command, listener, or
  supervision.

#### Scenario: A prepared transaction contains additional content

- **WHEN** any file, directory, link, or ambiguous journal field exists beyond
  that owned content, an owned file's digest differs, or the selection differs
  from the recorded prior selection
- **THEN** recovery fails closed before writing any journal
- **AND** preserves the complete transaction root and candidate generation.

#### Scenario: An unselected reverse candidate has no rollback snapshot

- **WHEN** a materialized reverse candidate was never selected
- **AND** selection, installed state, command ownership, immutable payload, and
  accepting runtime all prove the prior terminal generation
- **THEN** recovery closes the orphaned transaction without reading a rollback
  command snapshot
- **AND** preserves the selected payload, command, listener, and service.

#### Scenario: The unselected reverse candidate cannot prove terminal state

- **WHEN** selection, installed state, command ownership, immutable payload, or
  accepting runtime differs from the prior terminal generation
- **THEN** recovery fails closed without removing the candidate or transaction
- **AND** does not read absence of a snapshot as permission to invent state.

#### Scenario: Another lifecycle writer is active

- **WHEN** install, recover, reload, rollback, or uninstall already owns the
  product lifecycle mutation boundary
- **THEN** another lifecycle mutation is rejected before reading or changing
  transaction state
- **AND** status and doctor remain available as read-only observations.

#### Scenario: All identities agree

- **WHEN** release, complete file inventory, serving digest, receipt, manifest
  digest, transaction, and runtime state match the selected candidate
- **THEN** recovery finalizes or restores the exact prior payload as required
- **AND** clears the hold only after terminal binding succeeds.

#### Scenario: Any identity differs

- **WHEN** a required byte, path, mode, digest, PID, state, or journal field
  differs
- **THEN** recovery fails closed without changing the payload or journal.

#### Scenario: The transaction carrier is invalid

- **WHEN** recovery observes a symbolic-link or non-directory transaction root,
  a missing or symbolic-link journal, malformed or non-canonical JSON, an
  unsupported schema, or invalid current-schema fields
- **THEN** recovery fails before any lifecycle mutation
- **AND** identifies the exact failed invariant
- **AND** leaves all retained files and the independently serving runtime
  unchanged.

## ADDED Requirements

### Requirement: A failed or interrupted lifecycle write is bounded and recoverable

Every durable lifecycle file SHALL be written atomically through one owner.
A write that fails SHALL leave the target's prior bytes, or its absence,
unchanged and fail as one named lifecycle error, and every state that a
failed or killed lifecycle command leaves SHALL be recoverable by the product,
once the cause is gone, to exactly the state before the transaction or the
finalized candidate.

#### Scenario: One atomic write fails

- **WHEN** creating the temporary file, writing it, `fsync` or the replacement
  of the target fails, including for lack of space
- **THEN** the target keeps its prior bytes or its absence
- **AND** no temporary file of that write remains
- **AND** the command fails with a lifecycle error that names the file
  relative to its root and the operating-system error number, not
  `internal_error`.

#### Scenario: A transaction's durable write fails

- **WHEN** any durable write of a fresh installation, an upgrade, or a reverse
  rollback fails once, or fails with every later write as on a full disk
- **AND** the space returns and `recover` runs with the health that the
  listener then shows
- **THEN** recovery reports `not_required`, `closed`, or `rolled_back` and every
  product file equals its state before the transaction, or reports `finalized`
  and the installation equals the finalized candidate
- **AND** no transaction root, journal, or temporary file remains
- **AND** a later `install` is not refused because of the failure.

#### Scenario: A killed write left its temporary file

- **WHEN** a temporary file named for an owned file's atomic write remains and
  its process no longer exists
- **THEN** the next write of that file, the disposal of that file, or the
  terminal cleanup of the journal removes it
- **AND** a temporary file whose process still runs is kept.

#### Scenario: The journal names a state that no release writes

- **WHEN** the canonical journal of the current schema names an unknown state
- **THEN** `status` reports the transaction as invalid, and `recover`,
  `install`, `rollback`, and `reload` refuse before any change
- **AND** the journal and every other product file stay byte for byte.

#### Scenario: A lifecycle command is killed

- **WHEN** `install`, `rollback`, or `reload` of the released executable is
  killed while it changes the installation
- **THEN** `recover` reaches the prior or the candidate terminal state exactly,
  or reports `not_required` where no transaction remained
- **AND** no transaction root, journal, or temporary file remains, the service
  projections outside the isolated root are unchanged, and a listener serves
  the selected generation.
