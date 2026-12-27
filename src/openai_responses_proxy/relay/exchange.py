"""One upstream exchange and its bounded recovery state machine."""

from __future__ import annotations

import ssl
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from dataclasses import field
from http import HTTPStatus
from typing import TYPE_CHECKING
from typing import cast

import certifi

from openai_responses_proxy.protocol import response as live_response
from openai_responses_proxy.protocol.recovery import execution as execution_recovery
from openai_responses_proxy.protocol.recovery import input as input_recovery
from openai_responses_proxy.relay import cooldown
from openai_responses_proxy.relay import downstream
from openai_responses_proxy.relay import operational_log
from openai_responses_proxy.relay import recovery as recovery_state
from openai_responses_proxy.relay import telemetry
from openai_responses_proxy.relay import upstream as upstream_transport
from openai_responses_proxy.relay.upstream import ExchangeDeadlineError
from openai_responses_proxy.relay.upstream import UpstreamResponse
from openai_responses_proxy.runtime import config as runtime_config

if TYPE_CHECKING:
    from http.server import BaseHTTPRequestHandler

    from openai_responses_proxy.relay import addressing

_SETTINGS = runtime_config.load()
UPSTREAM_TIMEOUT = _SETTINGS.upstream_timeout
_MAX_ATTEMPTS = 4
_BACKOFFS = (0.4, 1.0, 2.0)


def _upstream_tls_context() -> ssl.SSLContext:
    """Build one verifying TLS context anchored to the packaged trust store.

    The native bundle ships no OpenSSL default trust directory, so host
    defaults cannot be relied on; certifi is the portable trust anchor.
    """
    return ssl.create_default_context(cafile=certifi.where())


_TLS_CONTEXT = _upstream_tls_context()
_DIRECT_OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({}),
    upstream_transport.RefuseRedirectHandler(),
    urllib.request.HTTPSHandler(context=_TLS_CONTEXT),
)


def urlopen_direct(
    request: urllib.request.Request, timeout: float, *, deadline: float | None = None
) -> UpstreamResponse:
    """Open one upstream request without system or environment HTTP proxies."""
    opener = (
        _DIRECT_OPENER
        if deadline is None
        else upstream_transport.deadline_opener(deadline, _TLS_CONTEXT)
    )
    return cast("UpstreamResponse", opener.open(request, timeout=timeout))


def open_readonly(
    url: str, method: str, headers: dict[str, str], *, deadline: float
) -> UpstreamResponse:
    """Acquire success or HTTP-error headers once within the catalog deadline."""
    timeout = deadline - time.monotonic()
    if timeout <= 0:
        raise ExchangeDeadlineError("catalog deadline expired before headers")
    try:
        response = urlopen_direct(_request(url, b"", method, headers), timeout, deadline=deadline)
    except urllib.error.HTTPError as error:
        response = cast("UpstreamResponse", error)
    if time.monotonic() >= deadline:
        response.close()
        raise ExchangeDeadlineError("catalog header deadline expired")
    return response


def _request(url: str, body: bytes, method: str, headers: dict[str, str]) -> urllib.request.Request:
    return urllib.request.Request(url, data=body or None, method=method, headers=headers)


@dataclass(slots=True)
class Exchange:
    """Carry one request through bounded upstream recovery attempts."""

    handler: BaseHTTPRequestHandler
    method: str
    request_id: int
    body: bytes
    url: str
    headers: dict[str, str]
    target: addressing.Target
    recovery: recovery_state.RecoverySession | None = None
    deadline: float = field(default_factory=lambda: time.monotonic() + UPSTREAM_TIMEOUT)

    def __post_init__(self) -> None:
        """Give the exchange a recovery session over its body when none is given."""
        if self.recovery is None:
            self.recovery = recovery_state.RecoverySession(self.body)

    @property
    def attempt_body(self) -> bytes:
        """Return the body of the next upstream attempt."""
        return self.recovery.attempt_body

    @property
    def used_input_variant_dialogue(self) -> bool:
        """Return whether the exchange spent its one input-variant dialogue retry."""
        return self.recovery.used_input_variant_dialogue

    def upstream(
        self, body: bytes | None = None, *, deadline: float | None = None
    ) -> UpstreamResponse:
        """Open one attempt within the original exchange and any narrower deadline."""
        deadline = self.deadline if deadline is None else min(self.deadline, deadline)
        timeout = min(UPSTREAM_TIMEOUT, deadline - time.monotonic())
        if timeout <= 0:
            raise ExchangeDeadlineError("upstream deadline expired before header acquisition")
        try:
            response = urlopen_direct(
                _request(
                    self.url,
                    self.attempt_body if body is None else body,
                    self.method,
                    self.headers,
                ),
                timeout=timeout,
                deadline=deadline,
            )
        except Exception as error:
            if time.monotonic() >= deadline:
                if isinstance(error, urllib.error.HTTPError):
                    error.close()
                raise ExchangeDeadlineError("upstream header deadline expired") from error
            raise
        if time.monotonic() >= deadline:
            response.close()
            raise ExchangeDeadlineError("upstream header deadline expired")
        return response

    def pause(self, delay: float) -> None:
        """Wait for recovery only when a subsequent attempt still fits the budget."""
        if time.monotonic() + delay >= self.deadline:
            raise ExchangeDeadlineError("upstream deadline cannot admit the retry delay")
        time.sleep(delay)
        if time.monotonic() >= self.deadline:
            raise ExchangeDeadlineError("upstream deadline expired during retry delay")

    def log(self, event: str, detail: str = "") -> None:
        """Record one request-scoped operational event without sensitive payloads."""
        path = operational_log.safe_request_path(self.handler.path)
        operational_log.log(
            f"req={self.request_id} event={event} upstream={self.target.origin} {detail}path={path}"
        )

    def can_reopen(self) -> bool:
        """Return whether the exchange admits one more upstream attempt before content."""
        return not self.recovery.used_input_variant_dialogue

    def send_stream_headers(self, response: UpstreamResponse) -> None:
        """Send the relayed stream headers of one upstream response."""
        downstream.send_stream_headers(self.handler, response)

    def accepted_recovery(self) -> None:
        """Record the response-failure recovery strategy accepted upstream."""
        self.recovery.accepted(self.log)

    def input_variant_accepted(self) -> None:
        """Record an input-variant dialogue recovery accepted upstream."""
        self.recovery.input_variant_accepted(self.log)

    def input_variant_exhausted(self, detail: str) -> None:
        """Record exhausted input-variant recovery with bounded diagnostic detail."""
        self.recovery.input_variant_exhausted(self.log, detail)

    def prepare_provider_bound_degradation(self) -> bool:
        """Project a degraded attempt body if it would replace any encrypted agent task."""
        return self.recovery.prepare_provider_bound_degradation()

    def apply_provider_bound_degradation(self) -> bool:
        """Make the prepared degraded body the exchange's one degraded attempt."""
        return self.recovery.apply_provider_bound_degradation(self.log)

    def provider_bound_accepted(self) -> None:
        """Record the degraded attempt accepted upstream, once its response completed."""
        self.recovery.provider_bound_accepted(self.log)

    def relay_degraded_http_error(self, error: urllib.error.HTTPError) -> None:
        """Relay an HTTP error raised by the degraded-attempt reopen before a stream."""
        try:
            payload = upstream_transport.read_body(
                cast("UpstreamResponse", error),
                self.deadline,
                downstream.MAX_RESPONSES_JSON_BYTES,
            )
            status_code, headers = error.code, error.headers
        except Exception:  # noqa: BLE001 upstream-outcome
            self.handler.close_connection = True
            self.log("sse_degraded_reopen_error_body_unreadable")
            return
        finally:
            error.close()
        classification = telemetry.classify_upstream_failure(status_code, payload, "", exact=False)
        telemetry.record_upstream_classification(classification)
        downstream.relay_error(self.handler, status_code, headers, payload)
        self.log(
            "sse_degraded_reopen_http_error",
            f"status={status_code} bytes={len(payload)} ",
        )


def _exhaust_response_failed(exchange: Exchange) -> None:
    telemetry.record_counter("response_failed_recovery_exhausted")
    telemetry.record_failure("response_failed_recovery_exhausted")
    attempts = (
        exchange.recovery.response_failed_stages
        + int(exchange.recovery.used_response_failed_dialogue)
        + 1
    )
    downstream.send_payload(
        exchange.handler,
        503,
        execution_recovery.exhausted_payload(attempts),
        retry_after="3",
    )
    exchange.log(
        "response_failed_recovery_exhausted",
        f"attempts={attempts} pair_safe_stages={exchange.recovery.response_failed_stages} "
        f"dialogue_recovery={exchange.recovery.used_response_failed_dialogue} upstream_status=400 ",
    )


def _http_error(exchange: Exchange, error: urllib.error.HTTPError, attempt: int) -> str:
    try:
        payload = upstream_transport.read_body(
            cast("UpstreamResponse", error), exchange.deadline, downstream.MAX_RESPONSES_JSON_BYTES
        )
        status_code, headers = error.code, error.headers
    except ExchangeDeadlineError:
        raise
    except Exception as failure:  # noqa: BLE001 upstream-outcome
        reason = (
            "response_too_large"
            if isinstance(failure, upstream_transport.ResponseSizeError)
            else operational_log.safe_exception_label(failure)
        )
        telemetry.record_failure("upstream_error_body_unreadable")
        downstream.send_payload(
            exchange.handler,
            502,
            live_response.error_payload(
                "Upstream error body could not be read safely; retry the turn",
                "upstream_unavailable",
                "upstream_error_body_unreadable",
                reason=reason,
            ),
        )
        exchange.log(
            "upstream_error_body_unreadable", f"upstream_status={error.code} reason={reason} "
        )
        return "terminal"
    finally:
        error.close()
    disposition = execution_recovery.retry_disposition(status_code, payload)
    rate_limited = status_code == HTTPStatus.TOO_MANY_REQUESTS
    exact = input_recovery.is_exact_validation_error(status_code, payload)
    classification = telemetry.classify_upstream_failure(
        status_code, payload, disposition, exact=exact
    )
    telemetry.record_upstream_classification(classification)
    if rate_limited:
        seconds = cooldown.retry_after_seconds(headers)
        cooldown.remember_failure(
            cooldown.rate_limit_key(exchange.target.origin), cooldown_seconds=seconds
        )
        telemetry.record_counter("provider_rate_limits")
        exchange.log("provider_rate_limit", f"cooldown_seconds={seconds} ")
    # One recovery lane per exchange: after an input-variant retry the refusal is relayed.
    if (
        classification == "provider_bound_encrypted_content"
        and not exchange.recovery.used_input_variant_dialogue
        and exchange.recovery.recover_provider_bound_degradation(exchange.log)
    ):
        return "retry"
    if exchange.recovery.used_capacity_recovery:
        telemetry.record_counter("input_capacity_recovery_rejected")
        telemetry.record_failure("input_capacity_recovery_rejected")
        exchange.log("input_capacity_recovery_rejected", f"upstream_status={status_code} ")
        downstream.relay_error(exchange.handler, status_code, headers, payload)
        return "terminal"
    if disposition == "capacity":
        if exchange.recovery.recover_capacity(exchange.log):
            return "retry"
        telemetry.record_failure("input_capacity_recovery_declined")
        downstream.relay_error(exchange.handler, status_code, headers, payload)
        return "terminal"
    if exchange.recovery.used_input_variant_dialogue:
        exchange.input_variant_exhausted(f"upstream_status={status_code} ")
        downstream.relay_error(exchange.handler, status_code, headers, payload)
        return "terminal"
    if exact and exchange.recovery.recover_input_variant(exchange.log):
        return "retry"
    if exchange.recovery.recover_response_failed(status_code, disposition, exchange.log):
        return "retry"
    if status_code == HTTPStatus.BAD_REQUEST and disposition == "full":
        _exhaust_response_failed(exchange)
        return "terminal"
    retry_ceiling = _MAX_ATTEMPTS - 1
    # Only compaction stages are subtracted: a dialogue recovery still spends retry budget.
    transient_retries_used = attempt - exchange.recovery.response_failed_stages
    retryable = disposition and status_code != HTTPStatus.BAD_REQUEST
    if retryable and transient_retries_used < retry_ceiling:
        delay = _BACKOFFS[min(transient_retries_used, len(_BACKOFFS) - 1)]
        exchange.log(
            "upstream_retry",
            f"status={status_code} disposition={disposition} "
            f"attempt={transient_retries_used + 1}/{retry_ceiling} delay_seconds={delay} ",
        )
        exchange.pause(delay)
        return "retry"
    if status_code == HTTPStatus.SERVICE_UNAVAILABLE:
        seconds = cooldown.retry_after_seconds(headers)
        cooldown.remember_failure(
            cooldown.unavailable_key(exchange.target.origin), cooldown_seconds=seconds
        )
        exchange.log("provider_unavailable_cooldown_started", f"seconds={seconds} ")
    downstream.relay_error(exchange.handler, status_code, headers, payload)
    telemetry.record_failure(classification)
    exchange.log(
        "upstream_http_terminal",
        f"status={status_code} response_bytes={len(payload)} attempts={attempt + 1} ",
    )
    return "terminal"


def _transport_error(exchange: Exchange, error: Exception, attempt: int) -> str:
    if isinstance(error, upstream_transport.UpstreamOutcomeUnknownError):
        # The upstream received the complete request; only a failure before that may be retried.
        detail = f"{operational_log.safe_exception_context(error.__cause__ or error)} "
        if exchange.recovery.used_input_variant_dialogue:
            exchange.input_variant_exhausted(detail)
        downstream.outcome_unknown(exchange, attempt + 1, "response_not_received", detail)
        return "terminal"
    if exchange.recovery.used_capacity_recovery or exchange.recovery.used_input_variant_dialogue:
        capacity = exchange.recovery.used_capacity_recovery
        kind = "capacity" if capacity else "input-variant"
        code = f"{'input_capacity' if capacity else 'input_variant'}_recovery_transport_error"
        if capacity:
            telemetry.record_failure(code)
        else:
            exchange.input_variant_exhausted(f"{operational_log.safe_exception_context(error)} ")
        downstream.send_payload(
            exchange.handler,
            502,
            live_response.error_payload(
                f"Upstream {kind} recovery transport failed; retry the turn",
                "upstream_unavailable",
                code,
            ),
        )
        if capacity:
            exchange.log(code, f"{operational_log.safe_exception_context(error)} ")
        return "terminal"
    transient_retries_used = attempt - exchange.recovery.response_failed_stages
    if transient_retries_used < _MAX_ATTEMPTS - 1:
        exchange.log(
            "upstream_transport_retry",
            f"attempt={transient_retries_used + 1}/{_MAX_ATTEMPTS - 1} "
            f"{operational_log.safe_exception_context(error)} ",
        )
        exchange.pause(_BACKOFFS[min(transient_retries_used, len(_BACKOFFS) - 1)])
        return "retry"
    _transport_exhausted(exchange, f"{operational_log.safe_exception_context(error)} ")
    return "terminal"


def _transport_exhausted(exchange: Exchange, detail: str) -> None:
    """Answer an exchange that has no attempt left, and name that ending."""
    telemetry.record_failure("upstream_transport_error")
    downstream.send_payload(
        exchange.handler,
        502,
        live_response.error_payload(
            "Upstream transport failed after bounded retries; retry the turn",
            "upstream_unavailable",
            "upstream_transport_error",
        ),
    )
    exchange.log("upstream_transport_exhausted", detail)


def open_upstream(exchange: Exchange) -> UpstreamResponse | None:
    """Open an upstream response or emit the bounded terminal error."""
    try:
        for attempt in range(
            _MAX_ATTEMPTS
            + recovery_state.RESPONSE_FAILED_MAX_STAGES
            + recovery_state.RESPONSE_FAILED_DIALOGUE_SLOTS
            + recovery_state.INPUT_VARIANT_DIALOGUE_SLOTS
            + recovery_state.PROVIDER_BOUND_DEGRADATION_SLOTS
        ):
            try:
                response = exchange.upstream()
            except urllib.error.HTTPError as error:
                outcome = _http_error(exchange, error, attempt)
                if outcome == "retry":
                    continue
                return None
            except ExchangeDeadlineError:
                raise
            except Exception as error:  # noqa: BLE001 upstream-outcome
                if _transport_error(exchange, error, attempt) == "retry":
                    continue
                return None
            exchange.accepted_recovery()
            return response
    except ExchangeDeadlineError:
        downstream.deadline_exceeded(exchange)
        return None
    # Every attempt went to a retry or a recovery, so no transport error ended the last one.
    _transport_exhausted(exchange, "exception=none ")
    return None
