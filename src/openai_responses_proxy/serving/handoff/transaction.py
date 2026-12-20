"""Protocol-v2 rolling handoff for OpenAI Responses Proxy.

This module owns the process-local transaction, listener transfer, parent/child
control channel, and bounded rollback semantics. The proxy entrypoint supplies
its admission counts, server construction, runtime identity, and logging
primitives through :class:`Context`.
"""

from __future__ import annotations

import contextlib
import os
import sys
import threading
import time
from dataclasses import dataclass
from dataclasses import replace
from typing import TYPE_CHECKING
from typing import TypedDict
from typing import cast

from openai_responses_proxy.runtime import config as runtime_config
from openai_responses_proxy.serving.handoff.protocol import HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS
from openai_responses_proxy.serving.handoff.protocol import HANDOFF_PROTOCOL_VERSION
from openai_responses_proxy.serving.handoff.protocol import HandoffChild
from openai_responses_proxy.serving.handoff.protocol import HandoffError
from openai_responses_proxy.serving.handoff.protocol import JsonObject
from openai_responses_proxy.serving.handoff.protocol import ReadOnlyJsonObject
from openai_responses_proxy.serving.handoff.protocol import listener_from_prepare
from openai_responses_proxy.serving.handoff.protocol import probe_health
from openai_responses_proxy.serving.handoff.protocol import (
    read_control_message as _read_control_message,
)
from openai_responses_proxy.serving.handoff.protocol import spawn_child
from openai_responses_proxy.serving.handoff.protocol import (
    write_control_message as _write_control_message,
)

if TYPE_CHECKING:
    import socket
    from collections.abc import Callable
    from http.server import ThreadingHTTPServer
    from pathlib import Path
    from typing import IO

    from openai_responses_proxy.serving import identity


class PreparedHandoff(TypedDict):
    """Validated replacement and bounded timing used at the commit barrier."""

    child: HandoffChild
    expected: JsonObject
    timeout_seconds: float
    lease_seconds: float


HANDOFF_READY_TIMEOUT_SECONDS = 30.0
HANDOFF_DEFAULT_LEASE_SECONDS = 30.0
HANDOFF_OUTCOME_WAIT_MARGIN_SECONDS = 1.0
SELECTED_GENERATION_HANDOFF_CAPABILITY = "selected-generation-handoff"
ADMISSION_PRESERVING_HANDOFF_CAPABILITY = "admission-preserving-handoff"

_IDENTITY_FIELDS = (
    "transaction_id",
    "release",
    "serving_payload_sha256",
    "release_receipt_sha256",
    "manifest_sha256",
)


class HandoffConflictError(HandoffError):
    """Another process-local handoff already owns the single-flight session."""


class HandoffRequestExpiredError(HandoffError):
    """A request reached the begin of its handoff later than its timeout after its accept."""


@dataclass(frozen=True)
class Context:
    """Proxy-owned primitives needed by the handoff transaction."""

    executable: Path
    state_root: Path
    successor_executable: Callable[[], Path]
    release_version: Callable[[], str]
    serving_payload_sha256: Callable[[], str | None]
    release_receipt_sha256: Callable[[], str | None]
    payload_manifest_sha256: Callable[[], str | None]
    committed_payload: Callable[[], identity.LoadedPayloadIdentity | None]
    response_gate_lock: threading.Lock
    active_responses: Callable[[], int]
    active_handlers: Callable[[], int]
    log: Callable[[str], None]
    server_factory: Callable[[socket.socket], ThreadingHTTPServer]


_HANDOFF_TRANSITIONS = {
    "idle": frozenset(("preparing",)),
    "preparing": frozenset(("ready", "aborting")),
    "ready": frozenset(("committing", "aborting")),
    "committing": frozenset(("serving", "aborting")),
    "serving": frozenset(("finalizing", "aborting")),
    "finalizing": frozenset(("finalized", "aborting")),
    "finalized": frozenset(("idle",)),
    "aborting": frozenset(("rolled_back",)),
    "rolled_back": frozenset(("idle",)),
}
_HANDOFF_LOCK = threading.RLock()
_HANDOFF_SESSION: dict[str, object] = {}


def validate_transition(current_state: str, target_state: str) -> bool:
    """Return whether one explicit protocol-v2 state transition is legal."""
    return target_state in _HANDOFF_TRANSITIONS.get(current_state, frozenset())


def reset_session_to_idle() -> None:
    """Reset the process-local transaction only after child cleanup is complete."""
    with _HANDOFF_LOCK:
        _HANDOFF_SESSION.clear()
        _HANDOFF_SESSION.update(
            state="idle",
            transaction_id=None,
            child_pid=None,
            outcome=None,
            outcome_ready=threading.Event(),
            lease_seconds=HANDOFF_DEFAULT_LEASE_SECONDS,
            drain_deadline=None,
        )


def _transition(target_state: str) -> None:
    with _HANDOFF_LOCK:
        current = str(_HANDOFF_SESSION.get("state", "idle"))
        if not validate_transition(current, target_state):
            raise HandoffError(f"illegal handoff transition {current}->{target_state}")
        _HANDOFF_SESSION["state"] = target_state


def disk_payload_matches_expected(expected: ReadOnlyJsonObject, context: Context) -> bool:
    """Verify the payload that a replacement child would load from disk."""
    committed = context.committed_payload()
    return (
        committed is not None
        and {key: expected.get(key) for key in committed.handoff()} == committed.handoff()
    )


def runtime_identity(context: Context) -> dict[str, object]:
    """Return secret-free process and transaction identity for health proofs."""
    with _HANDOFF_LOCK, context.response_gate_lock:
        state = str(_HANDOFF_SESSION.get("state", "idle"))
        return {
            "pid": os.getpid(),
            "handoff_protocol_version": HANDOFF_PROTOCOL_VERSION,
            # Protocol 2 names both fields; this release never closes admission.
            "accepting": True,
            "draining": False,
            "handoff_capabilities": [
                SELECTED_GENERATION_HANDOFF_CAPABILITY,
                ADMISSION_PRESERVING_HANDOFF_CAPABILITY,
            ],
            "handoff_transaction_id": _HANDOFF_SESSION.get("transaction_id"),
            "handoff_state": state,
            "payload_manifest_sha256": context.payload_manifest_sha256(),
            "active_handlers": context.active_handlers(),
        }


def _control_message(
    message_type: str, expected: ReadOnlyJsonObject, *, include_identity: bool = False
) -> JsonObject:
    message = {
        "type": message_type,
        "pid": expected["pid"],
        "transaction_id": expected["transaction_id"],
    }
    if include_identity:
        message.update(
            protocol_version=HANDOFF_PROTOCOL_VERSION,
            release=expected["release"],
            serving_payload_sha256=expected["serving_payload_sha256"],
            release_receipt_sha256=expected["release_receipt_sha256"],
            manifest_sha256=expected["manifest_sha256"],
        )
    return message


def _expected_serving_health(expected: ReadOnlyJsonObject) -> JsonObject:
    """Return the exact network-visible identity required before finalization."""
    return {
        "pid": expected["pid"],
        "handoff_protocol_version": HANDOFF_PROTOCOL_VERSION,
        "handoff_transaction_id": expected["transaction_id"],
        "release": expected["release"],
        "serving_payload_sha256": expected["serving_payload_sha256"],
        "release_receipt_sha256": expected["release_receipt_sha256"],
        "payload_manifest_sha256": expected["manifest_sha256"],
        "handoff_state": "serving",
        "accepting": True,
        "draining": False,
    }


def _expect_child_phase(
    child: HandoffChild,
    expected: ReadOnlyJsonObject,
    phase: str,
    timeout_seconds: float,
) -> None:
    """Require the replacement child to echo one exact protocol phase identity."""
    message = _control_message(phase, expected, include_identity=phase == "ready")
    if child.recv_message(timeout_seconds) != message:
        raise HandoffError(f"handoff child {phase.upper()} identity mismatch")


def _reset_after_abort() -> None:
    with _HANDOFF_LOCK:
        _HANDOFF_SESSION["state"] = "idle"
        _HANDOFF_SESSION.update(transaction_id=None, child_pid=None, recovering=False)
        _HANDOFF_SESSION.pop("child", None)


def _recover_claimed(child: HandoffChild) -> None:
    """Abort a child whose recovery this caller claimed; reset only when confirmed."""
    try:
        abort(child)
    except BaseException:
        with _HANDOFF_LOCK:
            _HANDOFF_SESSION["recovering"] = False
        raise
    _reset_after_abort()


def discard_preparation(child: HandoffChild | None) -> None:
    """Release preparation state only after confirming an owned child has exited.

    One caller at a time claims the recovery under the lock; a concurrent caller is refused
    as a conflict instead of resetting the session another caller now owns. An unconfirmed
    stop keeps ``state="aborting"`` and the child handle in the session, releases the claim
    so a later request can retry, and propagates the ``HandoffError``.
    """
    if child is not None:
        with _HANDOFF_LOCK:
            if _HANDOFF_SESSION.get("recovering"):
                raise HandoffConflictError("handoff is already in progress")
            _HANDOFF_SESSION["recovering"] = True
            _HANDOFF_SESSION["child"] = child
            with contextlib.suppress(HandoffError):
                _HANDOFF_SESSION["child_pid"] = child.runtime_pid
        _recover_claimed(child)
        return
    _reset_after_abort()


def _ignore_failure(action: Callable[[], object]) -> None:
    with contextlib.suppress(HandoffError, OSError):
        action()


def abort(child: HandoffChild) -> None:
    """Abort one child and confirm its exit before exposing rollback."""
    with _HANDOFF_LOCK:
        state = _HANDOFF_SESSION.get("state")
        if state not in {"rolled_back", "idle"}:
            _HANDOFF_SESSION["state"] = "aborting"
    _ignore_failure(lambda: child.send_message({"type": "abort"}))
    stopped = False
    for stop in (child.terminate_bounded, child.kill_bounded):
        with contextlib.suppress(OSError):
            stopped = stop(HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS)
        if stopped:
            break
    if not stopped:
        raise HandoffError("handoff child could not be confirmed exited")
    with _HANDOFF_LOCK:
        if state not in {"rolled_back", "idle"}:
            _HANDOFF_SESSION["state"] = "rolled_back"


def _require_begin_in_time(accepted_at: float | None, timeout_seconds: float) -> None:
    if accepted_at is None or time.monotonic() > accepted_at + timeout_seconds:
        raise HandoffRequestExpiredError("handoff request reached its begin after its timeout")


def _begin_preparing(
    expected: ReadOnlyJsonObject, timeout_seconds: float, lease_seconds: float
) -> None:
    """Enter the preparing session for one admitted request; the caller holds the lock."""
    _transition("preparing")
    _HANDOFF_SESSION.update(
        transaction_id=expected["transaction_id"],
        child_pid=None,
        outcome=None,
        outcome_ready=threading.Event(),
        lease_seconds=lease_seconds,
        timeout_seconds=timeout_seconds,
    )


def prepare(
    server: ThreadingHTTPServer,
    expected: ReadOnlyJsonObject,
    context: Context,
    *,
    accepted_at: float | None,
    timeout_seconds: float = HANDOFF_READY_TIMEOUT_SECONDS,
    lease_seconds: float = HANDOFF_DEFAULT_LEASE_SECONDS,
) -> PreparedHandoff:
    """Prepare and validate a non-accepting replacement without closing admission.

    ``accepted_at`` is the listener's monotonic stamp of the accept of the request's
    connection. The handoff begins only while the clock is no later than that stamp plus
    ``timeout_seconds``, the request's own timeout; a later request, and one without a stamp,
    is refused with the session unchanged. Every connection that the listener accepts later
    is stamped no earlier, so a controller that has an answer to a later health read knows
    that its request can begin no later than its timeout after that answer.
    """
    required = _IDENTITY_FIELDS
    if not isinstance(expected, dict) or any(
        not isinstance(expected.get(key), str) or not expected.get(key) for key in required
    ):
        raise HandoffError("handoff request identity is incomplete")
    with _HANDOFF_LOCK:
        # The clock is read under the lock, after any wait for it, and a request that passes
        # shows its session before the lock is released: no health read sees a session at
        # rest between the two.
        _require_begin_in_time(accepted_at, timeout_seconds)
        state = str(_HANDOFF_SESSION.get("state", "idle"))
        if state == "finalized" and _HANDOFF_SESSION.get("outcome") is None:
            # A listener created by a handoff reports its creating session until it begins
            # its own; only the retiring parent's finalized outcome refuses a new handoff.
            reset_session_to_idle()
            state = "idle"
        pending: HandoffChild | None = None
        if state == "aborting":
            child = _HANDOFF_SESSION.get("child")
            if child is None or _HANDOFF_SESSION.get("recovering"):
                raise HandoffConflictError("handoff is already in progress")
            pending = cast("HandoffChild", child)
            _HANDOFF_SESSION["recovering"] = True
        elif state != "idle" or _HANDOFF_SESSION.get("outcome") == "finalized":
            raise HandoffConflictError("handoff is already in progress")
        if pending is None:
            _begin_preparing(expected, timeout_seconds, lease_seconds)
    if pending is not None:
        _recover_claimed(pending)
        with _HANDOFF_LOCK:
            _require_begin_in_time(accepted_at, timeout_seconds)
            if _HANDOFF_SESSION.get("state") != "idle":
                raise HandoffConflictError("handoff is already in progress")
            _begin_preparing(expected, timeout_seconds, lease_seconds)
    child = None
    try:
        child_context = replace(context, executable=context.successor_executable())
        child = spawn_child(
            server.socket,
            expected,
            child_context,
            startup_timeout_seconds=timeout_seconds,
        )
        child_expected = {**expected, "pid": child.runtime_pid}
        _expect_child_phase(child, child_expected, "ready", timeout_seconds)
        with _HANDOFF_LOCK:
            _HANDOFF_SESSION.update(
                child_pid=child.runtime_pid, child=child, expected=dict(expected)
            )
            _transition("ready")
        return {
            "child": child,
            "expected": dict(expected),
            "timeout_seconds": timeout_seconds,
            "lease_seconds": lease_seconds,
        }
    except Exception as exc:
        discard_preparation(child)
        if isinstance(exc, HandoffError):
            raise
        raise HandoffError("handoff child preparation failed") from exc


def _set_outcome(outcome: str) -> None:
    with _HANDOFF_LOCK:
        _HANDOFF_SESSION["outcome"] = outcome
        event = _HANDOFF_SESSION.get("outcome_ready")
        if isinstance(event, threading.Event):
            event.set()


def _record_finalized() -> None:
    """Record the finalized state and outcome under one lock acquisition."""
    with _HANDOFF_LOCK:
        current = str(_HANDOFF_SESSION.get("state", "idle"))
        if not validate_transition(current, "finalized"):
            raise HandoffError(f"illegal handoff transition {current}->finalized")
        _HANDOFF_SESSION["state"] = "finalized"
        _set_outcome("finalized")


def commit(server: ThreadingHTTPServer, prepared: PreparedHandoff, context: Context) -> str:
    """Cross the accept barrier and either finalize or expose a resumable rollback."""
    child = prepared["child"]
    expected = prepared["expected"]
    child_expected = {**expected, "pid": child.runtime_pid}
    timeout_seconds = prepared["timeout_seconds"]
    accept_stopped = False
    phase = "shutdown"
    try:
        _transition("committing")
        with _HANDOFF_LOCK:
            _HANDOFF_SESSION["drain_deadline"] = time.monotonic() + prepared["lease_seconds"]
        server.shutdown()
        accept_stopped = True
        phase = "serving"
        child.send_message({"type": "commit"})
        _expect_child_phase(child, child_expected, "serving", timeout_seconds)
        _transition("serving")
        phase = "finalize"
        _transition("finalizing")
        child.send_message({"type": "finalize"})
        _expect_child_phase(child, child_expected, "finalized", timeout_seconds)
        _record_finalized()
    except Exception as exc:  # noqa: BLE001 handoff-rollback
        context.log(f"event=handoff_commit_failed phase={phase} exception={exc.__class__.__name__}")
        try:
            abort(child)
            outcome = "rolled_back"
        except Exception:  # noqa: BLE001 handoff-rollback
            outcome = "abort_unconfirmed"
        _set_outcome(outcome)
        if not accept_stopped:
            _ignore_failure(server.shutdown)
        return outcome
    else:
        return "finalized"


def _serve_until_stopped(
    server: ThreadingHTTPServer, initial_serving_thread: threading.Thread | None
) -> None:
    if initial_serving_thread is None:
        server.serve_forever()
    else:
        initial_serving_thread.join()


def _wait_for_handoff_outcome(context: Context) -> tuple[object, object]:
    with _HANDOFF_LOCK:
        state = str(_HANDOFF_SESSION.get("state", "idle"))
        outcome = _HANDOFF_SESSION.get("outcome")
        outcome_ready = _HANDOFF_SESSION.get("outcome_ready")
        raw_timeout = _HANDOFF_SESSION.get("timeout_seconds", 1.0)
    if outcome is None and state == "idle":
        return outcome, None
    timeout = float(raw_timeout) if isinstance(raw_timeout, (int, float)) else 1.0
    if (
        outcome is None
        and isinstance(outcome_ready, threading.Event)
        and not outcome_ready.is_set()
    ):
        outcome_ready.wait(
            timeout=2 * timeout
            + 2 * HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS
            + HANDOFF_OUTCOME_WAIT_MARGIN_SECONDS
        )
    with _HANDOFF_LOCK:
        outcome = _HANDOFF_SESSION.get("outcome")
        deadline = _HANDOFF_SESSION.get("drain_deadline")
        state = str(_HANDOFF_SESSION.get("state", "idle"))
    if outcome is None:
        context.log(f"event=handoff_outcome_missing state={state}")
    return outcome, deadline


def _finish_old_listener(context: Context, deadline: object) -> None:
    drain_deadline = deadline if isinstance(deadline, (int, float)) else time.monotonic()
    with context.response_gate_lock:
        active = max(context.active_responses(), context.active_handlers())
    while active > 0 and time.monotonic() < drain_deadline:
        time.sleep(0.05)
        with context.response_gate_lock:
            active = max(context.active_responses(), context.active_handlers())
    if active > 0:
        context.log(f"event=handoff_old_drain_expired remaining_active={active}")


def serve_with_resume(
    server: ThreadingHTTPServer,
    context: Context,
    *,
    initial_serving_thread: threading.Thread | None = None,
) -> None:
    """Serve until ordinary stop, finalized replacement, or a resumable rollback."""
    _serve_until_stopped(server, initial_serving_thread)
    while True:
        outcome, deadline = _wait_for_handoff_outcome(context)
        if outcome != "rolled_back":
            break
        reset_session_to_idle()
        server.serve_forever()
    if outcome == "finalized":
        _finish_old_listener(context, deadline)
    elif outcome == "abort_unconfirmed":
        context.log("event=handoff_abort_unconfirmed action=old_listener_exit")
    elif outcome is not None:
        context.log("event=handoff_outcome_unconfirmed action=old_listener_exit")


def _valid_prepare(message: object, context: Context) -> bool:
    if not isinstance(message, dict):
        return False
    expected = {
        "type": "prepare",
        "protocol_version": HANDOFF_PROTOCOL_VERSION,
        "release": context.release_version(),
        "serving_payload_sha256": context.serving_payload_sha256(),
        "release_receipt_sha256": context.release_receipt_sha256(),
        "manifest_sha256": context.payload_manifest_sha256(),
        "listener_fd": message.get("listener_fd"),
    }
    transaction_id = message.get("transaction_id")
    return (
        isinstance(transaction_id, str)
        and bool(transaction_id)
        and message == {**expected, "transaction_id": transaction_id}
    )


def _read_prepare(input_stream: IO[bytes], context: Context) -> JsonObject:
    """Read the parent's PREPARE and require the identity this child was started for."""
    prepare_message = _read_control_message(input_stream)
    if not _valid_prepare(prepare_message, context):
        raise HandoffError("handoff PREPARE identity mismatch")
    return prepare_message


def _expect_command(input_stream: IO[bytes], expected: str, label: str) -> None:
    """Read the parent's next command and require the expected phase."""
    command = _read_control_message(input_stream)
    if command == {"type": "abort"} and expected == "finalize":
        raise HandoffError("handoff parent aborted before FINALIZE")
    if command != {"type": expected}:
        raise HandoffError(f"handoff child did not receive {label}")


def _listener_port(server: ThreadingHTTPServer) -> int:
    """Return the serving listener's TCP port, or raise when it is not probeable."""
    address: object = getattr(server, "server_address", None)
    if not isinstance(address, (tuple, list)) or len(address) <= 1:
        raise HandoffError("handoff server has no probeable listener address")
    health_port = address[1]
    if not isinstance(health_port, int) or not 1 <= health_port <= runtime_config.MAX_TCP_PORT:
        raise HandoffError("handoff server has no valid listener port")
    return health_port


def run_child(context: Context) -> int:
    """Hold the inherited listener dormant until the parent crosses COMMIT."""
    input_stream = sys.stdin.buffer
    output_stream = sys.stdout.buffer
    server = None
    serving_thread = None
    try:
        _write_control_message(output_stream, {"type": "started", "pid": os.getpid()})
        prepare_message = _read_prepare(input_stream, context)
        _transition("preparing")
        with _HANDOFF_LOCK:
            _HANDOFF_SESSION.update(
                transaction_id=prepare_message["transaction_id"],
                child_pid=os.getpid(),
                expected={key: prepare_message[key] for key in _IDENTITY_FIELDS},
            )
        listener = listener_from_prepare(prepare_message)
        server = context.server_factory(listener)
        _transition("ready")
        child_expected = {**prepare_message, "pid": os.getpid()}
        _write_control_message(
            output_stream,
            _control_message("ready", child_expected, include_identity=True),
        )
        _expect_command(input_stream, "commit", "COMMIT")
        _transition("committing")
        _transition("serving")
        serving_thread = threading.Thread(
            target=server.serve_forever,
            daemon=True,
            name="responses-proxy-handoff-serving",
        )
        serving_thread.start()
        probe_health(
            _listener_port(server),
            timeout_seconds=HANDOFF_READY_TIMEOUT_SECONDS,
            expected=_expected_serving_health(child_expected),
        )
        _write_control_message(
            output_stream,
            _control_message("serving", child_expected),
        )
        _expect_command(input_stream, "finalize", "FINALIZE")
        _transition("finalizing")
        _transition("finalized")
        _write_control_message(output_stream, _control_message("finalized", child_expected))
    except Exception as exc:  # noqa: BLE001 handoff-rollback
        context.log(
            f"event=handoff_child_failed state={_HANDOFF_SESSION.get('state', 'idle')} "
            f"exception={exc.__class__.__name__}"
        )
        if server is not None:
            if serving_thread is not None:
                _ignore_failure(server.shutdown)
                serving_thread.join(timeout=2)
            _ignore_failure(server.server_close)
        return 1
    else:
        # The transaction is complete. The listener's serving life fails as the normal
        # listener's does, outside the transaction's rollback.
        serve_with_resume(server, context, initial_serving_thread=serving_thread)
        return 0


reset_session_to_idle()
