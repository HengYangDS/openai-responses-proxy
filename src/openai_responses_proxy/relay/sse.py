"""Validated Server-Sent Events relay for OpenAI Responses Proxy.

The module owns SSE framing, lazy downstream commitment, bounded pre-content
reconnects, and stream outcome accounting. JSON event mutation is delegated to
:mod:`openai_responses_proxy.protocol.response`; request admission and upstream
orchestration remain in :mod:`openai_responses_proxy.relay.responses`.
"""

from __future__ import annotations

import http.client
import time
import urllib.error
from contextlib import suppress
from typing import TYPE_CHECKING
from typing import NotRequired
from typing import TypedDict

from openai_responses_proxy.protocol import response as live_response
from openai_responses_proxy.relay import operational_log
from openai_responses_proxy.relay import telemetry
from openai_responses_proxy.relay import upstream as upstream_transport
from openai_responses_proxy.runtime import config as runtime_config

if TYPE_CHECKING:
    from collections.abc import Callable
    from http.server import BaseHTTPRequestHandler

    from openai_responses_proxy.relay.upstream import UpstreamResponse

UPSTREAM_READ_TIMEOUT = runtime_config.load().upstream_read_timeout
UPSTREAM_TIMEOUT = runtime_config.load().upstream_timeout
SSE_BUFFER_MAX_BYTES = runtime_config.load().sse_buffer_max_bytes
_HELD_TYPES = frozenset(("response.created", "response.in_progress"))
# A top-level `error` event ends a Responses stream like the three terminal response events.
_TERMINALS = frozenset(("response.completed", "response.failed", "response.incomplete", "error"))


class StreamResult(TypedDict):
    """Outcome of reading one upstream SSE response."""

    terminal: str | None
    events: int
    wrote_downstream: bool
    detail: str
    error: BaseException | None
    failure_code: NotRequired[str]
    upstream_request_id: NotRequired[str]
    last_event_type: NotRequired[str]
    error_code: NotRequired[str]
    provider_bound_refusal: NotRequired[bool]


class RelayResult(TypedDict):
    """Outcome of the bounded pre-content reconnect policy."""

    pre_content_exhausted: bool
    outcome_unknown: bool
    attempts: int
    result: StreamResult | None
    http_relayed: NotRequired[bool]


def exhausted_payload(attempts: int) -> bytes:
    """Return a retryable local failure after pre-content SSE exhaustion."""
    return live_response.error_payload(
        "Upstream stream ended before content after bounded reconnects; retry the turn",
        "upstream_unavailable",
        "stream_pre_content_exhausted",
        attempts=attempts,
    )


def _release_upstream(response: UpstreamResponse) -> None:
    """Release one upstream connection the relay will never read from again.

    A stream abandoned at its deadline, or replaced by a pre-content reconnect,
    would otherwise hold its socket until garbage collection.
    """
    with suppress(Exception):
        response.close()


class StreamBufferLimitError(ValueError):
    """Pending SSE data exceeded the process's declared byte budget."""


def _require_buffer_budget(size: int) -> None:
    if size > SSE_BUFFER_MAX_BYTES:
        raise StreamBufferLimitError("Pending SSE data exceeds its byte budget")


def _pop_event(buffer: bytearray, start: int) -> bytes | None:
    """Remove the first complete event, searching only the newly extended suffix."""
    separators = tuple(
        (index, len(marker))
        for marker in (b"\n\n", b"\r\n\r\n", b"\r\r")
        if (index := buffer.find(marker, start)) >= 0
    )
    if not separators:
        _require_buffer_budget(len(buffer))
        return None
    index, separator_length = min(separators)
    boundary = index + separator_length
    _require_buffer_budget(boundary)
    event = bytes(buffer[:boundary])
    del buffer[:boundary]
    return event


def _read_one_stream(
    handler: BaseHTTPRequestHandler,
    response: UpstreamResponse,
    on_first_write: Callable[[], None],
    deadline: float | None = None,
    *,
    hold_provider_bound: bool = False,
) -> StreamResult:
    """Relay one upstream stream while withholding retry-safe prelude events."""
    if deadline is None:
        deadline = time.monotonic() + UPSTREAM_TIMEOUT
    buffer = bytearray()
    event_count = 0
    terminal_event = None
    upstream_detail = "eof"
    upstream_error: BaseException | None = None
    failure_code, upstream_request_id = "unknown", "none"
    last_event_type, error_code = "none", "unknown"
    provider_bound_refusal = False
    wrote_downstream = False
    prelude = bytearray()
    prelude_bytes = 0

    def emit(data: bytes, *, hold: bool) -> None:
        nonlocal wrote_downstream, prelude_bytes
        if hold and not wrote_downstream:
            _require_buffer_budget(prelude_bytes + len(data))
            prelude.extend(b"%X\r\n%s\r\n" % (len(data), data))
            prelude_bytes += len(data)
            return
        if not wrote_downstream:
            on_first_write()
            wrote_downstream = True
        handler.wfile.write(prelude)
        handler.wfile.write(b"%X\r\n%s\r\n" % (len(data), data))
        prelude.clear()
        prelude_bytes = 0

    def process_event(event: bytes) -> None:
        nonlocal event_count, terminal_event, upstream_detail, upstream_error
        nonlocal failure_code, upstream_request_id, last_event_type, error_code
        nonlocal provider_bound_refusal
        try:
            payload = live_response.sse_event_data(event)
        except (TypeError, ValueError) as error:
            upstream_detail = "projection_failed"
            upstream_error = error
            failure_code = live_response.validation_reason(error)
            return
        event_count += 1
        event_type = payload.get("type") if isinstance(payload, dict) else None
        event_type = event_type if isinstance(event_type, str) else ""
        last_event_type = live_response.event_type_label(event_type)
        terminal_event = event_type if event_type in _TERMINALS else terminal_event
        if event_type == "error":
            error_code = live_response.stream_error_code(payload)
        response_body = payload.get("response") if isinstance(payload, dict) else None
        error = response_body.get("error") if isinstance(response_body, dict) else None
        if event_type == "response.failed":
            failure_code, upstream_request_id = live_response.failure_diagnostic(error)
        provider_bound = (event_type == "error" and error_code == "invalid_encrypted_content") or (
            event_type == "response.failed"
            and live_response.stream_error_code({"error": error}) == "invalid_encrypted_content"
        )
        provider_bound_refusal = provider_bound_refusal or provider_bound
        retryable = (
            event_type == "response.failed"
            and failure_code == "server_error"
            and isinstance(response_body, dict)
            and not response_body.get("output")
        )
        emit(
            event,
            hold=(
                payload is None
                or event_type in _HELD_TYPES
                or retryable
                or (provider_bound and hold_provider_bound and not wrote_downstream)
            ),
        )

    while True:
        clean_end = False
        try:
            chunk = upstream_transport.read_chunk(
                response, deadline, 8192, idle_timeout=UPSTREAM_READ_TIMEOUT
            )
            clean_end = not chunk
        except http.client.IncompleteRead as error:
            chunk = error.partial
            upstream_detail = "incomplete_read"
        except TimeoutError as error:
            upstream_detail, upstream_error = "timeout", error
            if (
                isinstance(error, upstream_transport.ExchangeDeadlineError)
                or time.monotonic() >= deadline
            ):
                upstream_detail = "deadline"
                break
            chunk = b""
        except Exception as error:  # noqa: BLE001 stream-outcome
            upstream_detail, upstream_error = "read_error", error
            chunk = b""
        search_start = max(0, len(buffer) - 3)
        buffer.extend(chunk)
        try:
            while (event := _pop_event(buffer, search_start)) is not None:
                process_event(event)
                search_start = 0
                if terminal_event is not None or upstream_detail == "projection_failed":
                    buffer.clear()
                    break
            if buffer and clean_end and upstream_detail == "eof":
                terminator = b"\n" if buffer.endswith(b"\n") else b"\n\n"
                process_event(bytes(buffer) + terminator)
                buffer.clear()
        except StreamBufferLimitError as error:
            terminal_event = None
            upstream_detail, failure_code = "buffer_limit", "stream_buffer_limit"
            upstream_error = error
            buffer.clear()
            break
        if not chunk or terminal_event is not None or upstream_detail == "projection_failed":
            break
    detail = terminal_event.rpartition(".")[2] if terminal_event is not None else upstream_detail
    return {
        "terminal": terminal_event,
        "events": event_count,
        "wrote_downstream": wrote_downstream,
        "detail": detail,
        "error": upstream_error,
        "failure_code": failure_code,
        "upstream_request_id": upstream_request_id,
        "last_event_type": last_event_type,
        "error_code": error_code,
        "provider_bound_refusal": provider_bound_refusal,
    }


def _reopen_stream(
    reopen: Callable[[float], UpstreamResponse],
    deadline: float,
    request_id: int,
    path: str,
) -> tuple[UpstreamResponse | None, bool, bool]:
    """Reopen the upstream after a failure; return (stream, outcome_unknown, deadline_hit)."""
    try:
        return reopen(deadline), False, False
    except Exception as error:  # noqa: BLE001 upstream-outcome
        operational_log.log(
            f"req={request_id} event=sse_reconnect_failed "
            f"exception={operational_log.safe_exception_label(error)} "
            f"path={operational_log.safe_request_path(path)}"
        )
        deadline_hit = (
            isinstance(error, upstream_transport.ExchangeDeadlineError)
            or time.monotonic() >= deadline
        )
        outcome_unknown = isinstance(error, upstream_transport.UpstreamOutcomeUnknownError)
        return None, outcome_unknown, deadline_hit


def _record_stream_failure(
    result: StreamResult,
    *,
    request_id: int,
    path: str,
    attempt: int,
    defer_provider_bound: bool,
) -> None:
    """Log a failed terminal event and classify any provider-bound refusal."""
    if result["terminal"] == "response.failed" and not defer_provider_bound:
        code = result.get("failure_code", "unknown")
        telemetry.record_upstream_classification(f"sse_{code}")
        operational_log.log(
            f"req={request_id} event=sse_upstream_failed code={code} "
            f"upstream_request_id={result.get('upstream_request_id', 'none')} "
            f"committed={result['wrote_downstream']} attempt={attempt} "
            f"path={operational_log.safe_request_path(path)}"
        )
    if result.get("provider_bound_refusal") is True:
        telemetry.record_upstream_classification("provider_bound_encrypted_content")


def _degrade_provider_bound(
    result: StreamResult,
    *,
    degrade: Callable[[], bool] | None,
    reopen: Callable[[float], UpstreamResponse] | None,
    deadline: float,
    request_id: int,
    path: str,
    attempt: int,
    relay_http_error: Callable[[urllib.error.HTTPError], None] | None,
) -> tuple[str, UpstreamResponse | None, bool]:
    """Make the one degraded attempt after a pre-commit provider-bound refusal.

    Returns ``(action, stream, outcome_unknown)``: ``"skip"`` when no degraded
    attempt applies, ``"stop"`` when the refusal stands as the result, and
    ``"reopen"`` with the degraded attempt's stream.
    """
    if not (
        result.get("provider_bound_refusal") is True
        and not result["wrote_downstream"]
        and degrade is not None
        and reopen is not None
    ):
        return "skip", None, False
    operational_log.log(
        f"req={request_id} event=sse_upstream_failed "
        f"code=invalid_encrypted_content committed=False attempt={attempt} "
        f"path={operational_log.safe_request_path(path)}"
    )
    if time.monotonic() >= deadline:
        result["detail"] = "deadline"
        return "stop", None, False
    if not degrade():
        return "stop", None, False
    try:
        reopened = reopen(deadline)
    except urllib.error.HTTPError as error:
        if relay_http_error is not None:
            relay_http_error(error)
            return "http_relayed", None, False
        error.close()
        operational_log.log(
            f"req={request_id} event=sse_reconnect_failed exception=HTTPError "
            f"path={operational_log.safe_request_path(path)}"
        )
        return "stop", None, False
    except Exception as error:  # noqa: BLE001 upstream-outcome
        operational_log.log(
            f"req={request_id} event=sse_reconnect_failed "
            f"exception={operational_log.safe_exception_label(error)} "
            f"path={operational_log.safe_request_path(path)}"
        )
        deadline_hit = (
            isinstance(error, upstream_transport.ExchangeDeadlineError)
            or time.monotonic() >= deadline
        )
        outcome_unknown = isinstance(error, upstream_transport.UpstreamOutcomeUnknownError)
        if deadline_hit:
            result["detail"] = "deadline"
        return "stop", None, outcome_unknown
    if time.monotonic() >= deadline:
        result["detail"] = "deadline"
        _release_upstream(reopened)
        return "stop", None, False
    return "reopen", reopened, False


def _outcome_unknown(
    result: StreamResult, *, headers_sent: bool, reopened_outcome_unknown: bool
) -> bool:
    """Whether an uncommitted stream's upstream outcome cannot be known."""
    return not headers_sent and (
        reopened_outcome_unknown
        or (
            result["terminal"] is None
            and result["detail"] not in {"projection_failed", "deadline", "buffer_limit"}
        )
    )


def _record_stream_outcome(
    result: StreamResult, *, pre_content_exhausted: bool, outcome_unknown: bool
) -> None:
    """Count and record the stream's terminal outcome."""
    if result["terminal"] == "response.completed":
        telemetry.record_counter("streams_completed")
        telemetry.record_counter("responses_completed")
    elif result["terminal"] == "response.incomplete":
        telemetry.record_counter("streams_incomplete")
        telemetry.record_failure("stream_response_incomplete")
    else:
        telemetry.record_counter("streams_failed")
        detail = result["detail"]
        if detail == "projection_failed":
            telemetry.record_counter("stream_projection_failures")
            telemetry.record_failure("stream_projection_failed")
        elif outcome_unknown:
            # The exchange owner reports the outcome-unknown failure once, for streams and JSON
            # alike.
            pass
        elif pre_content_exhausted:
            telemetry.record_counter("streams_pre_content_exhausted")
            telemetry.record_failure("stream_pre_content_exhausted")
        else:
            telemetry.record_failure(f"stream_{detail}")


def relay(
    handler: BaseHTTPRequestHandler,
    response: UpstreamResponse,
    path: str,
    request_id: int,
    reopen: Callable[[float], UpstreamResponse] | None = None,
    *,
    degrade: Callable[[], bool] | None = None,
    send_headers: Callable[[UpstreamResponse], None] | None = None,
    accepted: Callable[[], None] | None = None,
    deadline: float | None = None,
    relay_http_error: Callable[[urllib.error.HTTPError], None] | None = None,
) -> RelayResult:
    """Relay validated SSE with retries only before downstream commitment.

    ``accepted`` is called when the client has the upstream's stream: its headers were sent,
    and neither a rejected event nor the byte budget cut it. The call comes before the line
    that names the stream's ending, so that a step of the exchange stands before that line.
    """
    headers_sent = False
    send_headers = send_headers or (lambda _: None)

    def on_first_write(stream: UpstreamResponse) -> None:
        nonlocal headers_sent
        send_headers(stream)
        headers_sent = True

    max_attempts = 6 if reopen is not None else 1
    backoffs = (1.0, 2.0, 4.0, 6.0, 8.0)
    if deadline is None:
        deadline = time.monotonic() + UPSTREAM_TIMEOUT

    def read(stream: UpstreamResponse, *, hold_provider_bound: bool = False) -> StreamResult:
        try:
            # The client gets the header fields of the stream whose content it receives.
            return _read_one_stream(
                handler,
                stream,
                lambda: on_first_write(stream),
                deadline,
                hold_provider_bound=hold_provider_bound,
            )
        finally:
            _release_upstream(stream)

    hold_refusal = degrade is not None and reopen is not None
    result = read(response, hold_provider_bound=hold_refusal)
    attempts_started = 1
    reopened_outcome_unknown = False
    http_relayed = False
    for attempt in range(max_attempts):
        terminal = result["terminal"]
        _record_stream_failure(
            result,
            request_id=request_id,
            path=path,
            attempt=attempt + 1,
            defer_provider_bound=(
                bool(result.get("provider_bound_refusal"))
                and not result["wrote_downstream"]
                and hold_refusal
            ),
        )
        action, reopened, outcome_unknown = _degrade_provider_bound(
            result,
            degrade=degrade,
            reopen=reopen,
            deadline=deadline,
            request_id=request_id,
            path=path,
            attempt=attempt + 1,
            relay_http_error=relay_http_error,
        )
        if action != "skip":
            degrade = None
        if action == "http_relayed":
            http_relayed = True
            attempts_started += 1
            break
        if action == "reopen" and reopened is not None:
            attempts_started += 1
            result = read(reopened)
            continue
        if action == "stop":
            if result.get("provider_bound_refusal") is True and not result["wrote_downstream"]:
                attempts_started += 1
            reopened_outcome_unknown = outcome_unknown
            break
        # Only an explicit pre-content failure is reopened. After any other ending the upstream
        # may have accepted the request, so it is not sent again.
        if (
            result["wrote_downstream"]
            or terminal != "response.failed"
            or result["detail"] in {"projection_failed", "deadline", "buffer_limit"}
        ):
            break
        delay = backoffs[min(attempt, len(backoffs) - 1)]
        if reopen is None or attempt == max_attempts - 1 or time.monotonic() + delay >= deadline:
            break
        telemetry.record_counter("streams_pre_content_reconnect_attempts")
        why = terminal
        operational_log.log(
            f"req={request_id} event=sse_pre_content_reconnect reason={why} "
            f"events={result['events']} attempt={attempt + 1}/{max_attempts - 1} "
            f"path={operational_log.safe_request_path(path)}"
        )
        time.sleep(delay)
        if time.monotonic() >= deadline:
            break
        attempts_started += 1
        reopened, outcome_unknown, deadline_hit = _reopen_stream(reopen, deadline, request_id, path)
        if reopened is None:
            if deadline_hit:
                result["detail"] = "deadline"
            reopened_outcome_unknown = outcome_unknown
            break
        result = read(reopened, hold_provider_bound=hold_refusal)
    pre_content_exhausted = not headers_sent
    outcome_unknown = _outcome_unknown(
        result, headers_sent=headers_sent, reopened_outcome_unknown=reopened_outcome_unknown
    )
    if headers_sent:
        if result["terminal"] is not None:
            handler.wfile.write(b"0\r\n\r\n")
        else:
            handler.close_connection = True
    _record_stream_outcome(
        result, pre_content_exhausted=pre_content_exhausted, outcome_unknown=outcome_unknown
    )
    delivered = headers_sent and result["detail"] not in {"projection_failed", "buffer_limit"}
    # A degraded attempt that the upstream refused again was not accepted upstream.
    delivered = delivered and not (
        result.get("provider_bound_refusal") is True
        and result["terminal"] in {"error", "response.failed"}
    )
    if accepted is not None and delivered:
        accepted()
    safe_path = operational_log.safe_request_path(path)
    # An upstream's word stands last in its line: the log's redaction of a credential-shaped
    # word also takes the word after it.
    if result["terminal"] is not None:
        code = (
            f" code={result.get('error_code', 'unknown')}" if result["terminal"] == "error" else ""
        )
        operational_log.log(
            f"req={request_id} event=sse_terminal terminal={result['terminal']} "
            f"events={result['events']} path={safe_path}{code}"
        )
    else:
        detail = result["detail"]
        error = result["error"]
        operational_log.log(
            f"req={request_id} event=sse_end_without_terminal detail={detail} "
            f"exception={operational_log.safe_exception_label(error) if error else 'none'} "
            f"reason={result.get('failure_code', 'unknown')} "
            f"events={result['events']} path={safe_path} "
            f"last={result.get('last_event_type', 'none')}"
        )
    return {
        "pre_content_exhausted": pre_content_exhausted and not http_relayed,
        "outcome_unknown": outcome_unknown,
        "attempts": attempts_started,
        "result": result,
        "http_relayed": http_relayed,
    }
