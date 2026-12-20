# Design

## Context

The listener process (`serving/entrypoint.py`) builds a `ThreadingHTTPServer`
(`serving/server.py`) whose `Handler` routes loopback requests to the relay and to
`serving/control.py`. A lifecycle transition asks the running listener for `POST /control/handoff`.
`serving/handoff/transaction.py` owns the protocol-v2 state machine (`idle → preparing → ready →
committing → serving → finalizing → finalized`, with `aborting → rolled_back`); it spawns the
replacement through `serving/handoff/protocol.py::spawn_child`, which starts the installed
executable with `--internal-handoff-child` in a new session. The native launcher starts the
Python runtime as a separate process, and the runtime announces its own PID (`started`) that
`await_runtime` binds as `runtime_pid`. Payload identity lives in `serving/identity.py` and
`serving/digest.py` over the selector and manifest owned by `serving/inventory.py`.

## Goals / Non-Goals

- Goal: a handoff never reports an exit it has not proved, never leaves a session in a state no
  later request can leave, bounds every wait it makes, logs every failure it returns, and keeps
  idle connections from holding the drain.
- Non-goal: changing the handoff wire protocol, the health field set, the retry and timeout
  constants of the relay, the native launcher, or the lifecycle controller's recovery rules.

## Decisions

### D1 — Child stop proves the runtime PID exited (`serving/handoff/protocol.py`)

- `spawn_child` starts the child in a new session (`start_new_session=True`), so the launcher's
  PID is its process group ID. `HandoffChild.terminate_bounded` and `kill_bounded` signal the
  group with `os.killpg(self.process.pid, signal.SIGTERM | signal.SIGKILL)` while the launcher is
  unreaped (`self.process.returncode is None`) or its bound runtime PID has not exited, then wait
  for the launcher and poll the runtime PID until the bound.
- `await_runtime` captures the runtime PID's identity (psutil create time, when readable).
  `_stop_bounded` returns `True` only when the launcher has exited and the bound runtime PID is
  gone: no such process, a zombie, or a different create time. A PID whose state cannot be read
  is not exited (E2). Without a bound runtime PID, only the launcher's exit is required.

### D2 — A retiring parent refuses a second handoff (`serving/handoff/transaction.py`)

- `prepare` refuses a session whose outcome is `finalized` (the retiring parent) with
  `HandoffConflictError`, which the control surface answers with `409 handoff_in_progress`. The
  parent leaves the session `finalized` until it exits.
- A listener created by a handoff reports `state="finalized"` with no outcome until it begins its
  own handoff; `prepare` resets that successor session to `idle` and begins the new handoff, as
  before.
- The transition to `finalized` and the outcome `finalized` are written under one
  `_HANDOFF_LOCK` acquisition, so a reader never sees one without the other.

### D3 — An unconfirmed abort stays recoverable (`serving/handoff/transaction.py`)

- `discard_preparation` clears the session only when the abort is confirmed (`rolled_back`). When
  the abort is unconfirmed, the session keeps `state="aborting"`, `transaction_id`, `child_pid`
  and the child handle, and the `HandoffError` propagates.
- `prepare` under the lock: a session in `aborting` with a child handle claims the recovery
  (`recovering`) before the lock is released, aborts the child outside the lock before the idle
  check; a confirmed abort resets it to `idle` and the prepare continues; an unconfirmed abort
  clears the claim, keeps the child handle and raises again. An `aborting` session without a
  child handle, or whose recovery another request already claimed, is refused as a conflict, so a
  concurrent request cannot reset a session the first request now owns.

### D4 — Outcome wait covers the commit worst case (`serving/handoff/transaction.py`)

- `commit` waits at most `timeout` for the child's `serving` message and `timeout` for its
  `finalized` message; on failure, `abort` waits `HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS` for
  terminate and again for kill. The outcome wait is therefore
  `2 * timeout + 2 * HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS + HANDOFF_OUTCOME_WAIT_MARGIN_SECONDS`
  (1 s), so a worst-case abort records its outcome before the wait ends.
- `_wait_for_handoff_outcome` takes the context's log callback; when the event is not set after
  that wait and the outcome is still `None`, it logs `event=handoff_outcome_missing state=<state>`.

### D5 — A child failure is logged (`serving/handoff/transaction.py`)

- `run_child`'s handler logs `event=handoff_child_failed state=<state> exception=<class>` before
  closing the server and returning 1.

### D6 — A failed commit-thread start aborts the child (`serving/control.py`)

- When `threading.Thread(...).start()` raises `RuntimeError`, `prepare_handoff` calls
  `handoff.discard_preparation(prepared["child"])`: it aborts the child and resets the session to
  `idle` when exit is confirmed (D3 keeps it recoverable otherwise), then answers
  `503 handoff_prepare_failed` (or the refusal of the unconfirmed abort).

### D7 — Payload identity reads return `None` instead of raising (`serving/entrypoint.py`)

- `_handoff_context`'s `committed_payload` resolves the selected executable inside
  `try: ... except (OSError, ValueError): return None`, so an unreadable selector or payload is
  "no committed payload" (the control surface answers `409`), not a traceback.

### D8 — Listener bind failure is logged (`serving/entrypoint.py`)

- `run` wraps `create_server()` in `try: ... except OSError as exc:`, logs
  `event=listener_bind_failed listener=<host>:<port> exception=<label>` and returns 2.

### D9 — Write-only server slot is removed (`serving/entrypoint.py`, `serving/handoff/transaction.py`)

- `_ListenerProcess.server`, `_set_server_instance` and `Context.set_server_instance` are
  removed; `run_child` no longer calls the setter.

### D10 — Idle kept-alive connections are bounded and counted only while serving (`serving/server.py`)

- `Handler` arms a socket timeout (`IDLE_KEEPALIVE_TIMEOUT_SECONDS = 5.0`) before the base class
  reads the next request line. The timeout stays armed while the request line and headers are
  read; once `parse_request` returns (the request is parsed), the timeout is cleared to `None`
  before the request is dispatched, so the relay's deadline derivation sees the same connection
  timeout it saw before. A client that stalls before ending its headers therefore also times out.
- A `TimeoutError` raised before any request line is read ends the connection quietly
  (`close_connection = True`); one raised after a line was read propagates.
- The handler count moves from `process_request_thread` (whole thread lifetime) to the request:
  `parse_request` calls `admission.begin_handler()`, and `handle_one_request`'s `finally` calls
  `admission.end_handler()` when it began. An idle kept-alive connection therefore holds
  `active_handlers` at zero, and handoff drain does not wait on it.

### D11 — Selector schema version is an integer (`serving/identity.py`)

- `read_payload_selection` requires `type(value.get("schema_version")) is int` and equal to
  `PAYLOAD_SELECTOR_SCHEMA`, so `true` and `1.0` are refused.

### D12 — Candidate executable path comes from the inventory (`serving/identity.py`)

- `selected_payload_executable` builds the candidate as
  `control_root / PAYLOAD_GENERATIONS_DIRNAME / selected.active / inventory.EXECUTABLE`, replacing
  `"bin" / executable.name`.

### D13 — Digest encode failures are `PayloadDigestError` (`serving/digest.py`)

- `canonical_json` and `aggregate_file_digests_sha256` translate `UnicodeEncodeError` into
  `PayloadDigestError`, so a lone surrogate in a selector or digest map is a named invalid input.

### D14 — Handoff test fixtures (`tests/serving/handoff/fixtures.py`, `tests/serving/handoff/subprocess/fixtures.py`)

- Drop the unused `urllib.parse` and `urllib.error` imports; the health poll predicate catches
  `http.client.IncompleteRead` beside the existing exceptions.

## Risks / Trade-offs

- `os.killpg` requires the child to have stayed in the session group it was started in. The native
  launcher does not call `setsid`; if it ever did, the group signal would not reach the runtime
  and the runtime-PID proof (D1) would report the stop as unconfirmed instead of claiming success.
- A finalized parent now answers a second handoff with `409` instead of beginning a new one; a
  controller that retried on a kept-alive connection must send a new request, which reaches the
  successor or a closed connection.
- The keep-alive idle timeout (5 s) is shorter than the default handoff lease (30 s). A client
  that keeps a connection idle longer than 5 s receives a closed connection and reconnects; no
  relay deadline changes.
- An unconfirmed abort keeps the child handle in the process-local session; the next prepare
  retries the stop before any new child starts.

## Review outcome

Independent review of `53b5e26a..aa0266fc` (fresh read-only reviewer on a detached `/tmp`
checkout) returned one Critical, one Important and three Minor findings. All five are answered.

- **Critical — a successor listener could not begin a second handoff.** `prepare` refused every
  `finalized` session, but a listener created by a handoff reports `state="finalized"` with no
  outcome until it begins its own; only the retiring parent writes `outcome="finalized"`. D2 now
  refuses `outcome == "finalized"` and recycles the successor shape to `idle`, with
  `test_a_listener_created_by_a_handoff_begins_a_new_handoff`.
- **Important — concurrent `prepare` on an `aborting` session could reset a live session.** The
  recovery is now claimed under `_HANDOFF_LOCK` (`recovering`); a concurrent request is refused
  with `HandoffConflictError`, and an unconfirmed stop releases the claim so a later request can
  retry. Covered by
  `test_a_second_prepare_during_an_unconfirmed_abort_recovery_is_refused` (D3).
- **Minor — outcome wait had no margin.** Added `HANDOFF_OUTCOME_WAIT_MARGIN_SECONDS = 1.0` and
  the test now asserts the wait is at least the worst case (D4).
- **Minor — retired-name assertions in `tests/serving/test_entrypoint.py`.** Replaced with
  positive equality on the declared `_ListenerProcess` and `Context` field lists.
- **Minor — headers were read without the idle bound.** `parse_request` now clears the timeout
  after the headers are parsed, so a stalled header read is bounded too; covered by
  `test_parse_request_keeps_the_idle_timeout_until_the_headers_are_read` (D10).
- **Re-check on `9a315dee`.** The reviewer confirmed all five findings resolved and no new
  Critical or Important issue. Two non-blocking notes stand: a request arriving between the
  recovery reset and the next `_begin_preparing` can win the session (the first requester gets
  409, no state corruption), and a header-stall timeout propagates through `handle_error` as a
  logged error, as D10 states.
