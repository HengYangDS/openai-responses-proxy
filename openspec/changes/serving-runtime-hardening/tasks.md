# Tasks

## 1. Serving and runtime hardening

- [ ] 1.1 Write failing tests for: a handoff child whose launcher exits while the runtime lives (the kill path proves the runtime PID exited); a second handoff on a finalized parent refused with `handoff_in_progress`; an unconfirmed abort followed by a later `prepare` that completes; a commit whose `timeout_seconds` is 0.1 and a missing outcome logged; a child failure logged with its state and exception; a commit-thread start failure that aborts the child and returns to `idle`; a `committed_payload` that raises resolving the selector; a listener bind failure logged and exiting 2; an idle kept-alive connection closed after the idle bound and not counted as an active handler during handoff drain; a selector with `schema_version: true` refused; a lone surrogate in a selector raising `PayloadDigestError`. Update existing expectations where these contracts change. Done when the new tests fail for the documented reason and the unaffected serving suite passes.
- [ ] 1.2 Implement D1–D14 in `serving/handoff/protocol.py`, `serving/handoff/transaction.py`, `serving/control.py`, `serving/entrypoint.py`, `serving/server.py`, `serving/identity.py`, `serving/digest.py`, `tests/serving/handoff/fixtures.py` and `tests/serving/handoff/subprocess/fixtures.py`. Done when the serving suite passes.
- [ ] 1.3 Run `mise run quick` and the formatting and type checks. Done when all pass.
- [ ] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
