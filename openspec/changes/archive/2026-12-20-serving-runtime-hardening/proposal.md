# Proposal

## Why

Thirteen spots in the serving and handoff runtime let an unproved process exit, a stale session
state, an unhandled exception or an unbounded idle connection decide whether the listener hands
off safely and stays observable (plan 2026-12-17, P6; root causes W3 and E1/E5):

- `serving/handoff/protocol.py::HandoffChild._stop_bounded` proves exit only for the launcher
  process it started. The runtime is a separate PID bound by `await_runtime`, so a launcher that
  exits while the runtime lives leaves the listener held by a process the parent believes it
  stopped.
- `serving/handoff/transaction.py::prepare` resets a `finalized` session to `idle`, so a second
  handoff request on a retiring parent's kept-alive connection can start a second child on the
  same listener; the transition to `finalized` and its outcome are also recorded in two lock
  acquisitions.
- `serving/handoff/transaction.py::_reset_preparation` clears the session after an unconfirmed
  `abort`, leaving the session in `aborting` with no child handle, so every later `prepare` is
  refused forever.
- `serving/handoff/transaction.py::_wait_for_handoff_outcome` waits `max(1, 3 * timeout + 5)`
  seconds, which is shorter than the commit worst case (`2 * timeout + 2 * 5` seconds) when
  `timeout < 5`, and a missing outcome exits without a log line.
- `serving/handoff/transaction.py::run_child` returns 1 on any exception without logging its
  cause.
- `serving/control.py::prepare_handoff` starts the commit thread after preparing the child; a
  `RuntimeError` from `Thread.start` leaves a live unowned child in `ready`.
- `serving/entrypoint.py` builds `committed_payload` from `selected_payload_executable`, which
  raises `ValueError`/`OSError` instead of returning `None`; a bind failure in `run` is unhandled
  and unlogged; `_ListenerProcess.server` and `Context.set_server_instance` are write-only.
- `serving/server.py` never bounds an idle kept-alive connection and counts a handler for the
  whole thread lifetime, so idle connections hold `active_handlers` above zero and handoff drain
  waits out its lease while threads accumulate.
- `serving/identity.py` accepts `schema_version` by value equality (`true` and `1.0` match 1) and
  builds the candidate executable path from `executable.name` and a hardcoded `"bin"` instead of
  the declared inventory.
- `serving/digest.py` raises a raw `UnicodeEncodeError` on a lone surrogate instead of
  `PayloadDigestError`.
- `tests/serving/handoff/fixtures.py` imports `urllib.parse` unused and its health poll predicate
  does not catch `IncompleteRead`; `tests/serving/handoff/subprocess/fixtures.py` imports
  `urllib.error` unused.

## What Changes

- Stopping a handoff child signals the child's process group while the launcher is unreaped and
  returns exit only when the launcher and the bound runtime PID are both gone.
- A retiring parent whose session is `finalized` refuses a second handoff with
  `handoff_in_progress`; state and outcome change under one lock.
- An unconfirmed abort keeps the child handle; a later `prepare` finishes the abort before
  beginning, and clears the session only after exit is confirmed.
- The outcome wait bound is derived from the commit worst case (`2 * timeout + 2 * child exit
  timeout`), and a missing outcome is logged.
- A child exception is logged with its state and exception class.
- A commit thread that cannot start aborts the prepared child, returns the session to `idle` and
  answers `503 handoff_prepare_failed`.
- `committed_payload` returns `None` when the selector or payload cannot be resolved; a listener
  bind failure is logged and exits with code 2; the write-only server field and setter are
  removed.
- An idle kept-alive connection times out after a bounded wait and is closed quietly; a handler is
  counted active only from the parsed request line to the end of its request, and the timeout is
  cleared before the request is dispatched so relay deadlines keep their own derivation.
- The selector requires `type(schema_version) is int` and builds the candidate from
  `inventory.EXECUTABLE`; digest encode failures raise `PayloadDigestError`.
- The two handoff test fixtures drop their unused imports and the health poll predicate catches
  `IncompleteRead`.

Not breaking: the CLI surface, wire protocol, health fields, storage layout and loopback boundary
are unchanged; no dependency is added.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-upgrade`: a handoff child's exit is proved for its runtime PID; a finalized parent
  refuses a second handoff; an unconfirmed abort stays recoverable; the outcome wait covers the
  commit worst case and a missing outcome is logged; child and bind failures are logged; a
  failed commit-thread start aborts the prepared child; payload identity treats unreadable
  selectors as unavailable, requires an integer selector schema and derives the candidate from
  the declared inventory; digest encode failures are named; idle kept-alive connections are
  bounded and handlers are counted only while serving.

## Impact

- `src/openai_responses_proxy/serving/handoff/protocol.py`
- `src/openai_responses_proxy/serving/handoff/transaction.py`
- `src/openai_responses_proxy/serving/control.py`
- `src/openai_responses_proxy/serving/entrypoint.py`
- `src/openai_responses_proxy/serving/server.py`
- `src/openai_responses_proxy/serving/identity.py`
- `src/openai_responses_proxy/serving/digest.py`
- `tests/serving/handoff/fixtures.py`, `tests/serving/handoff/subprocess/fixtures.py`
- Tests: `tests/serving/handoff/test_child.py`, `tests/serving/handoff/test_state_machine.py`,
  `tests/serving/handoff/test_resume.py`, `tests/serving/handoff/test_control.py`,
  `tests/serving/handoff/test_health.py`, `tests/serving/test_entrypoint.py`,
  `tests/serving/test_server.py`, `tests/serving/test_identity.py`,
  `tests/serving/handoff/subprocess/test_transition.py`.
- Acceptance: the serving suite, then the Change's full proof and hosted CI. This Change states
  no release, installation or runtime-acceptance claim.
