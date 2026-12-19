# Proposal

## Why

Four gaps remain in the payload transaction and recovery state machine.

`_begin_transaction` compares a candidate release against the installed record only. When the
record is absent and a valid generation selector is present, the comparison is skipped, so an
older or equal release is admitted over the selected generation. A crash between activation and
finalization leaves exactly that state.

`_retained_predecessor` raises when the selected predecessor's payload directory is gone. Its
own docstring and `recovery._reconcile` both treat a vanished predecessor as absent, so a
finalization whose predecessor was already disposed fails into `recovery_required` and cannot
finish.

When `commit_projection` fails after mutation and the rollback also fails, the raised error says
only "payload commit failed and rollback failed"; the commit failure's own summary is lost.

`_purged_release` accepts any non-empty string as the manifest release, while a persisted
journal requires a strict `MAJOR.MINOR.PATCH` version. A damaged manifest therefore lets `purge`
write a journal that `read_journal` refuses, so an interrupted purge cannot resume.

## What Changes

- `_begin_transaction` gates the downgrade and replay refusal on the control generation the
  selection actually names, whenever either the installed record or a selection is present; a
  fresh install stays uncompared.
- `_retained_predecessor` returns `None` when the predecessor directory is gone, and
  `_select_retention` selects the candidate with no predecessor.
- `commit_projection` names both the commit failure and the rollback failure summaries when both
  fail.
- `_purged_release` requires a strict release version and a sha256 receipt digest from the
  manifest before any purge journal is written.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-upgrade`: adds the selection-based downgrade and replay gate, vanished-predecessor
  finalization, combined commit and rollback failure reporting, and purge manifest validation.

## Impact

- Product code: `lifecycle/transaction/execution.py`,
  `lifecycle/transaction/completion.py`.
- Tests: `tests/lifecycle/transaction/` (admission, failure injection, recovery completion,
  disposal, damaged state).
- No change to the CLI surface, wire protocol, storage layout or loopback boundary.
