"""Downstream HTTP framing and streaming relay."""

from __future__ import annotations

import contextlib
import http.client
import time
import urllib.error
from typing import TYPE_CHECKING
from typing import Protocol
from typing import cast

from openai_responses_proxy.protocol import response as live_response
from openai_responses_proxy.relay import operational_log
from openai_responses_proxy.relay import sse
from openai_responses_proxy.relay import telemetry
from openai_responses_proxy.relay import upstream as upstream_transport

if TYPE_CHECKING:
    import io
    from collections.abc import Callable
    from collections.abc import Generator
    from http.server import BaseHTTPRequestHandler

    from openai_responses_proxy.relay.upstream import ResponseHeaders
    from openai_responses_proxy.relay.upstream import UpstreamResponse

# Fields that belong to one connection (RFC 9110, section 7.6.1) and fields that each side frames
# or negotiates for itself, so the proxy never passes them on in either direction.
HOP_BY_HOP = frozenset(
    {
        "connection",
        "proxy-connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailer",
        "transfer-encoding",
        "upgrade",
        "host",
        "content-length",
        "accept-encoding",
    }
)
# Statuses whose response never carries a body (RFC 9110, sections 15.3.5 and 15.4.5).
_BODILESS_STATUSES = frozenset({204, 304})


def end_to_end_fields(headers: ResponseHeaders) -> list[tuple[str, str]]:
    """Return the fields to pass on: none of HOP_BY_HOP and none that `Connection` names."""
    named = {
        option.strip().lower()
        for name, value in headers.items()
        if name.lower() == "connection"
        for option in value.split(",")
    }
    return [
        (name, value)
        for name, value in headers.items()
        if name.lower() not in HOP_BY_HOP and name.lower() not in named
    ]


MAX_RESPONSES_JSON_BYTES = 8 * 1024 * 1024
# A client that closes or resets its connection ends a read or a write with one of these.
CLIENT_CLOSED = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)
# A write that starts after the exchange deadline, which only its one structured
# failure does, shares this short budget instead of an unbounded wait.
LATE_FAILURE_WRITE_SECONDS = 1.0


class DownstreamDeadlineError(TimeoutError):
    """The downstream client did not accept a write within the exchange deadline.

    The timeout is the client's, so this is no ``ExchangeDeadlineError``: a handler of the
    exchange's own deadline would answer the same connection a second time.
    """


class _DeadlineWriter:
    """Spend the exchange's remaining time on every downstream write.

    A client that stops reading would otherwise hold its handler thread, the
    upstream connection and the admission slot until it disconnects.
    """

    def __init__(self, handler: BaseHTTPRequestHandler, deadline: float) -> None:
        self._writer = handler.wfile
        self._connection = handler.connection
        self._timeout = handler.connection.gettimeout()
        self._deadline = deadline
        self._late_deadline: float | None = None

    def write(self, data: bytes) -> int:
        now = time.monotonic()
        limit = self._deadline
        if now >= limit:
            if self._late_deadline is None:
                self._late_deadline = now + LATE_FAILURE_WRITE_SECONDS
            limit = self._late_deadline
        remaining = limit - now
        if remaining <= 0:
            raise DownstreamDeadlineError("downstream write deadline expired")
        self._connection.settimeout(
            remaining if self._timeout is None else min(self._timeout, remaining)
        )
        try:
            return self._writer.write(data)
        except TimeoutError as error:
            raise DownstreamDeadlineError(
                "downstream client did not accept the response before its deadline"
            ) from error

    def flush(self) -> None:
        self._writer.flush()

    def __getattr__(self, name: str) -> object:
        return getattr(self._writer, name)


@contextlib.contextmanager
def write_deadline(handler: BaseHTTPRequestHandler, deadline: float) -> Generator[None]:
    """Bound every downstream status, header, event and terminal write by ``deadline``."""
    writer = handler.wfile
    timeout = handler.connection.gettimeout()
    handler.wfile = cast("io.BufferedIOBase", _DeadlineWriter(handler, deadline))
    try:
        yield
    finally:
        handler.wfile = writer
        handler.connection.settimeout(timeout)


class Exchange(Protocol):
    """Exchange surface required by the downstream relay."""

    handler: BaseHTTPRequestHandler
    request_id: int
    used_input_variant_dialogue: bool
    deadline: float

    def upstream(
        self, body: bytes | None = None, *, deadline: float | None = None
    ) -> UpstreamResponse:
        """Open the current attempt within an optional existing deadline."""
        ...

    def log(self, event: str, detail: str = "") -> None:
        """Record a bounded request event."""
        ...

    def input_variant_accepted(self) -> None:
        """Record accepted input-variant recovery."""
        ...

    def input_variant_exhausted(self, detail: str) -> None:
        """Record exhausted input-variant recovery."""
        ...

    def prepare_provider_bound_degradation(self) -> bool:
        """Project a degraded attempt body if it would replace any encrypted agent task."""
        ...

    def apply_provider_bound_degradation(self) -> bool:
        """Make the prepared degraded body the exchange's one degraded attempt."""
        ...

    def provider_bound_accepted(self) -> None:
        """Record the degraded attempt accepted upstream."""
        ...


def send_payload(
    handler: BaseHTTPRequestHandler,
    status: int,
    payload: bytes,
    *,
    content_type: str = "application/json",
    retry_after: str | None = None,
    close: bool = False,
) -> None:
    """Send one length-delimited local response."""
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    if retry_after is not None:
        handler.send_header("Retry-After", retry_after)
    if close:
        handler.send_header("Connection", "close")
    handler.send_header("Content-Length", str(len(payload)))
    handler.end_headers()
    handler.wfile.write(payload)


def _send_relayed_fields(
    handler: BaseHTTPRequestHandler, status: int, headers: ResponseHeaders
) -> None:
    """Start a relayed response with the upstream's fields, its `Server` and `Date` included.

    The proxy adds a `Date` only when the upstream sent none (RFC 9110, section 6.6.1), so each
    field appears once.
    """
    handler.send_response_only(status)
    dated = False
    for name, value in end_to_end_fields(headers):
        handler.send_header(name, value)
        dated = dated or name.lower() == "date"
    if not dated:
        handler.send_header("Date", handler.date_time_string())


def relay_error(
    handler: BaseHTTPRequestHandler,
    status: int,
    headers: ResponseHeaders,
    payload: bytes,
) -> None:
    """Relay one bounded upstream HTTP error."""
    _send_relayed_fields(handler, status, headers)
    handler.send_header("Content-Length", str(len(payload)))
    handler.end_headers()
    handler.wfile.write(payload)


def _send_stream_headers(handler: BaseHTTPRequestHandler, response: UpstreamResponse) -> None:
    _send_relayed_fields(handler, response.status, response.headers)
    handler.send_header("Transfer-Encoding", "chunked")
    handler.end_headers()


def relay_sse(exchange: Exchange, response: UpstreamResponse) -> None:
    """Relay one Responses SSE stream with bounded pre-content recovery."""
    degraded_in_stream = False

    def reopen(deadline: float) -> UpstreamResponse:
        return exchange.upstream(deadline=deadline)

    def degrade() -> bool:
        nonlocal degraded_in_stream
        degraded_in_stream = exchange.apply_provider_bound_degradation()
        return degraded_in_stream

    def accepted() -> None:
        exchange.input_variant_accepted()
        if degraded_in_stream:
            exchange.provider_bound_accepted()

    def relay_http_error(error: urllib.error.HTTPError) -> None:
        """Relay an HTTP error raised by the degraded-attempt reopen before a stream."""
        try:
            payload = upstream_transport.read_body(
                cast("UpstreamResponse", error), exchange.deadline, MAX_RESPONSES_JSON_BYTES
            )
            status_code, headers = error.code, error.headers
        except Exception:  # noqa: BLE001 upstream-outcome
            exchange.handler.close_connection = True
            exchange.log("sse_degraded_reopen_error_body_unreadable")
            return
        finally:
            error.close()
        classification = telemetry.classify_upstream_failure(status_code, payload, "", exact=False)
        telemetry.record_upstream_classification(classification)
        relay_error(exchange.handler, status_code, headers, payload)
        exchange.log(
            "sse_degraded_reopen_http_error",
            f"status={status_code} bytes={len(payload)} ",
        )

    will_degrade = (
        not exchange.used_input_variant_dialogue and exchange.prepare_provider_bound_degradation()
    )
    try:
        result = sse.relay(
            exchange.handler,
            response,
            exchange.handler.path,
            exchange.request_id,
            reopen=None if exchange.used_input_variant_dialogue else reopen,
            degrade=degrade if will_degrade else None,
            send_headers=lambda delivered: _send_stream_headers(exchange.handler, delivered),
            accepted=accepted,
            deadline=exchange.deadline,
            relay_http_error=relay_http_error if will_degrade else None,
        )
        stream = result["result"]
        if result.get("http_relayed") is True:
            return
        if (
            result["pre_content_exhausted"]
            and stream is not None
            and (stream["detail"] == "deadline" or time.monotonic() >= exchange.deadline)
        ):
            deadline_exceeded(exchange)
        elif stream is not None and stream["detail"] == "projection_failed":
            if result["pre_content_exhausted"]:
                send_payload(
                    exchange.handler,
                    503,
                    live_response.error_payload(
                        "Upstream stream could not be projected safely; retry the turn",
                        "upstream_unavailable",
                        "stream_projection_failed",
                    ),
                    retry_after="3",
                )
            exchange.log("sse_projection_failed")
        elif stream is not None and stream["detail"] == "buffer_limit":
            if result["pre_content_exhausted"]:
                send_payload(
                    exchange.handler,
                    503,
                    live_response.error_payload(
                        "Upstream stream exceeded its pending byte budget",
                        "upstream_unavailable",
                        "stream_buffer_limit",
                    ),
                )
            exchange.log("sse_buffer_limit")
        elif result["outcome_unknown"]:
            if exchange.used_input_variant_dialogue:
                exchange.input_variant_exhausted("")
            # After a pre-content response.failed, only the reopened request can have been lost.
            reopened = stream is not None and stream["terminal"] == "response.failed"
            outcome_unknown(
                exchange,
                result["attempts"],
                "response_not_received" if reopened else "stream_ended_before_content",
            )
        elif result["pre_content_exhausted"]:
            if exchange.used_input_variant_dialogue:
                exchange.input_variant_exhausted("")
            send_payload(
                exchange.handler,
                503,
                sse.exhausted_payload(result["attempts"]),
                retry_after="3",
            )
            exchange.log("sse_pre_content_exhausted", f"attempts={result['attempts']} ")
    except CLIENT_CLOSED:
        client_closed(exchange)
    except DownstreamDeadlineError:
        exchange.handler.close_connection = True
        exchange.log("downstream_write_deadline")
    except Exception as error:  # noqa: BLE001 stream-outcome
        exchange.handler.close_connection = True
        exchange.log(
            "stream_handler_exception",
            f"exception={operational_log.safe_exception_label(error)} ",
        )


def _read_chunk(response: UpstreamResponse, deadline: float, max_bytes: int) -> tuple[bytes, bool]:
    try:
        return upstream_transport.read_chunk(response, deadline, max_bytes), False
    except http.client.IncompleteRead as error:
        return error.partial, True


def _arm_write_timeout(
    handler: BaseHTTPRequestHandler, deadline: float, original_timeout: float | None
) -> None:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise upstream_transport.ExchangeDeadlineError("catalog downstream deadline expired")
    handler.connection.settimeout(
        remaining if original_timeout is None else min(original_timeout, remaining)
    )


def send_catalog_failure(
    handler: BaseHTTPRequestHandler, status: int, code: str, *, timeout: float
) -> None:
    """Deliver one local failure with a finite independent error-write budget."""
    previous_timeout = handler.connection.gettimeout()
    handler.close_connection = True
    try:
        with contextlib.suppress(OSError):
            _arm_write_timeout(handler, time.monotonic() + timeout, previous_timeout)
            send_payload(
                handler,
                status,
                live_response.error_payload(
                    "Upstream model catalog unavailable; retry discovery shortly",
                    "upstream_unavailable",
                    code,
                ),
                close=True,
            )
    finally:
        handler.connection.settimeout(previous_timeout)


def relay_readonly_body(
    handler: BaseHTTPRequestHandler,
    response: UpstreamResponse,
    *,
    deadline: float,
    max_bytes: int,
    log_failure: Callable[[str], None],
    deadline_failure: Callable[[BaseException], None] | None = None,
) -> None:
    """Relay catalog success or error once within its shared time and byte limits.

    Once the headers are sent, a failure can only close the connection; ``log_failure``
    receives the failure's secret-free detail. A deadline before the headers are committed
    is answered by ``deadline_failure`` instead.
    """
    previous_timeout = handler.connection.gettimeout()
    native = response.fp if isinstance(response, urllib.error.HTTPError) else response
    remaining_bytes = max_bytes
    committed = False
    try:
        _arm_write_timeout(handler, deadline, previous_timeout)
        if response.status in _BODILESS_STATUSES:
            _send_relayed_fields(handler, response.status, response.headers)
            handler.end_headers()
            committed = True
            return
        _send_stream_headers(handler, response)
        committed = True
        while True:
            chunk, terminal = _read_chunk(response, deadline, min(8192, remaining_bytes + 1))
            overflow = len(chunk) > remaining_bytes
            chunk = chunk[:remaining_bytes]
            if chunk:
                _arm_write_timeout(handler, deadline, previous_timeout)
                handler.wfile.write(b"%X\r\n%s\r\n" % (len(chunk), chunk))
                remaining_bytes -= len(chunk)
            # Bounded stdlib reads can return EOF with Content-Length still unmet.
            if overflow:
                handler.close_connection = True
                log_failure("reason=overflow")
                return
            if terminal:
                handler.close_connection = True
                log_failure("reason=incomplete_read")
                return
            if (
                not chunk
                and isinstance(native, http.client.HTTPResponse)
                and native.length is not None
                and native.length != 0
            ):
                handler.close_connection = True
                log_failure("reason=length_mismatch")
                return
            if not chunk:
                break
        _arm_write_timeout(handler, deadline, previous_timeout)
        handler.wfile.write(b"0\r\n\r\n")
    except upstream_transport.ExchangeDeadlineError as error:
        handler.close_connection = True
        if committed or deadline_failure is None:
            log_failure(f"exception={operational_log.safe_exception_label(error)}")
        else:
            deadline_failure(error)
    except Exception as error:  # noqa: BLE001 stream-outcome
        handler.close_connection = True
        log_failure(f"exception={operational_log.safe_exception_label(error)}")
    finally:
        try:
            response.close()
        finally:
            handler.connection.settimeout(previous_timeout)


def _invalid_responses_success(exchange: Exchange, reason: str) -> None:
    telemetry.record_counter("invalid_responses_success_bodies")
    telemetry.record_failure("invalid_responses_success_body")
    send_payload(
        exchange.handler,
        503,
        live_response.error_payload(
            "Upstream returned an invalid successful Responses body; retry the turn",
            "upstream_unavailable",
            "invalid_responses_success_body",
            reason=reason,
        ),
        retry_after="3",
    )
    exchange.log("invalid_responses_success_body", f"reason={reason} ")


def client_closed(exchange: Exchange) -> None:
    """Name a client's close of an admitted response once, and end its connection.

    The handler neither reads from nor writes to that connection again, so nothing meets the
    close a second time.
    """
    exchange.handler.close_connection = True
    exchange.log("downstream_client_closed")


def deadline_exceeded(exchange: Exchange) -> None:
    """Report one expired exchange before any downstream commitment."""
    telemetry.record_failure("upstream_deadline_exceeded")
    send_payload(
        exchange.handler,
        504,
        live_response.error_payload(
            "Upstream exchange exceeded its total deadline; retry the turn",
            "upstream_unavailable",
            "upstream_deadline_exceeded",
        ),
    )
    exchange.log("upstream_deadline_exceeded")


def outcome_unknown(exchange: Exchange, attempts: int, reason: str, detail: str = "") -> None:
    """Fail one uncommitted exchange without resending its request.

    The upstream may already have accepted that request.
    """
    telemetry.record_counter("upstream_outcome_unknown")
    telemetry.record_failure("upstream_outcome_unknown")
    send_payload(
        exchange.handler,
        502,
        live_response.error_payload(
            "Upstream connection ended after the complete request was sent; the provider may "
            "have accepted it, so the proxy did not send it again. Retry the turn if it did not "
            "complete",
            "upstream_unavailable",
            "upstream_outcome_unknown",
            reason=reason,
            attempts=attempts,
        ),
    )
    exchange.log("upstream_outcome_unknown", f"reason={reason} attempts={attempts} {detail}")


def relay_responses_json(exchange: Exchange, response: UpstreamResponse) -> None:
    """Validate one complete non-stream Responses body before commitment."""
    try:
        body = upstream_transport.read_body(response, exchange.deadline, MAX_RESPONSES_JSON_BYTES)
        payload, status = live_response.validate_json_response(body)
    except upstream_transport.ExchangeDeadlineError:
        deadline_exceeded(exchange)
        return
    except upstream_transport.ResponseSizeError:
        _invalid_responses_success(exchange, "response_too_large")
        return
    except http.client.IncompleteRead:
        _invalid_responses_success(exchange, "incomplete_read")
        return
    except TypeError, ValueError:
        _invalid_responses_success(exchange, "invalid_terminal_json")
        return
    except Exception as error:  # noqa: BLE001 stream-outcome
        _invalid_responses_success(exchange, operational_log.safe_exception_label(error))
        return
    finally:
        response.close()

    send_payload(exchange.handler, response.status, payload)
    telemetry.record_counter("responses_completed")
    exchange.input_variant_accepted()
    exchange.provider_bound_accepted()
    exchange.log("json_terminal", f"status={status} ")
