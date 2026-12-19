# Design

## Context

`runtime-upgrade` requires that a released payload is never downgraded or replayed over the
selected generation and that a transaction either reaches its terminal state or keeps a
recoverable journal. The transaction state machine in
`lifecycle/transaction/execution.py` and `lifecycle/transaction/completion.py` has four gaps
against that contract: the version gate reads only the installed record, a vanished predecessor
blocks finalization, a double failure hides its first cause, and purge can persist a journal
whose release field later fails validation.

## Goals / Non-Goals

- Goal: a candidate older than or equal to the selected control generation is refused even when
  the installed record is absent.
- Goal: finalization completes when the predecessor directory is already gone, retaining no
  predecessor.
- Goal: a commit failure followed by a rollback failure reports both summaries.
- Goal: purge refuses a manifest whose release or receipt field is invalid before writing any
  journal, and succeeds once the manifest is valid.
- Non-goal: protocol correctness, supervision and any later phase of the 2026-12-17 plan.
- Non-goal: any change to the CLI surface, storage layout or wire protocol.

## Decisions

### D1 — The version gate follows the generation the selection names

`_begin_transaction` keeps its refusal for an installed record without a selector. When either
the installed record or a selection is present, it reads the control generation's committed
payload identity through `generation.require_control_context` and applies
`records.compare_versions` to the candidate against it: less refuses downgrade, equal refuses
replay. A fresh install (no record and no selection) stays uncompared.

### D2 — A gone predecessor directory is no predecessor

`_retained_predecessor` returns `None` when `generation.path(ctx, previous).is_dir()` is false,
the same predicate `recovery._reconcile` uses. `_select_retention` then selects the active
candidate with `predecessor=None`. A predecessor that exists but is invalid (for example a
symbolic link) is still refused by `generation.select`.

### D3 — A double failure names both summaries

In `commit_projection`'s failure handler, when rollback raises `InstallError`, the raised
`InstallError` reports `payload commit failed: <failure_summary(commit)>; rollback failed:
<failure_summary(rollback)>`, chained from the rollback error, matching the wording used in
`deployment/apply.py`.

### D4 — Purge validates the manifest release strictly

`_purged_release` requires `records.is_version(release)` and `digest.is_sha256(receipt_sha256)`;
anything else raises `InstallError("installed payload manifest is invalid")` before the journal
is built or written. The existing manifest integrity check in `owned_payload_files` still runs
for the file inventory.

## Risks / Trade-offs

- A selection that exists while the installed record is absent now has its version checked
  against the selected control payload; an upgrade from such a state still proceeds when the
  candidate is newer. No upgrade path is removed.
- A predecessor path that is neither present nor a symbolic link is dropped; an existing file or
  symbolic link is passed to `generation.select` and refused before the selector is written.
- The same vanished-predecessor state on the rollback branch (`admit_prior_projection`) is not
  changed here and still refuses; it is left for a later change.
- The strict release predicate stays at the purge boundary; `verify_payload_manifest` continues
  to accept any non-empty release string.
