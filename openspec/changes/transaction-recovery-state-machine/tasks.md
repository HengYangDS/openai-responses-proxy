# Tasks

## 1. Failing tests for the transaction recovery state machine

- [ ] 1.1 Add a test in `tests/lifecycle/transaction/test_admission.py` that removes the installed record while a valid selector remains, begins a transaction with an older and with the same release, and asserts refusal ("downgrade", "replay") with no live write. Done when it fails against the current code.
- [ ] 1.2 Add a test in `tests/lifecycle/transaction/recovery/test_completion.py` that interrupts an upgrade after activation, deletes the prior generation directory, and asserts recovery finalizes with the predecessor dropped. Done when it fails against the current code.
- [ ] 1.3 Add a test in `tests/lifecycle/transaction/test_failure_injection.py` that fails a materialized commit and then fails rollback, and asserts the raised `InstallError` names both the commit summary and the rollback summary. Done when it fails against the current code.
- [ ] 1.4 Add a test in `tests/lifecycle/transaction/test_disposal.py` that damages the manifest release field with no installed record, asserts `purge` raises "manifest" before any journal exists and leaves bytes unchanged, then restores the manifest and asserts `purge` succeeds. Done when it fails against the current code.

## 2. Implementation

- [ ] 2.1 `lifecycle/transaction/execution.py`: gate the downgrade and replay comparison on the selected control generation whenever a record or selection exists. Done when 1.1 passes.
- [ ] 2.2 `lifecycle/transaction/completion.py`: return `None` from `_retained_predecessor` when the predecessor directory is gone; validate `records.is_version(release)` in `_purged_release`. Done when 1.2 and 1.4 pass.
- [ ] 2.3 `lifecycle/transaction/execution.py`: include both failure summaries in the commit-plus-rollback failure. Done when 1.3 passes.

## 3. Verification and closeout

- [ ] 3.1 Run the transaction suite, then `mise run quick` and formatting/type checks. Done when all pass.
- [ ] 3.2 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
