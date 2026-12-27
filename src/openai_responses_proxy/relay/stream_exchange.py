"""The exchange surface and recovery steps that the SSE relay admits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import Protocol

if TYPE_CHECKING:
    import urllib.error
    from collections.abc import Callable
    from http.server import BaseHTTPRequestHandler

    from openai_responses_proxy.relay.upstream import UpstreamResponse


class StreamExchange(Protocol):
    """Exchange surface required by the SSE relay."""

    handler: BaseHTTPRequestHandler
    request_id: int
    deadline: float

    def can_reopen(self) -> bool:
        """Return whether the exchange admits one more upstream attempt before content."""
        ...

    def upstream(
        self, body: bytes | None = None, *, deadline: float | None = None
    ) -> UpstreamResponse:
        """Open the current attempt within an optional existing deadline."""
        ...

    def log(self, event: str, detail: str = "") -> None:
        """Record a bounded request event."""
        ...

    def prepare_provider_bound_degradation(self) -> bool:
        """Project a degraded attempt body if it would replace any encrypted agent task."""
        ...

    def apply_provider_bound_degradation(self) -> bool:
        """Make the prepared degraded body the exchange's one degraded attempt."""
        ...

    def input_variant_accepted(self) -> None:
        """Record accepted input-variant recovery."""
        ...

    def provider_bound_accepted(self) -> None:
        """Record the degraded attempt accepted upstream."""
        ...

    def send_stream_headers(self, response: UpstreamResponse) -> None:
        """Send the relayed stream headers of one upstream response."""
        ...

    def relay_degraded_http_error(self, error: urllib.error.HTTPError) -> None:
        """Relay an HTTP error raised by the degraded-attempt reopen before a stream."""
        ...


@dataclass(frozen=True, slots=True)
class StreamRecovery:
    """The stream recovery steps one exchange admits."""

    reopen: Callable[[float], UpstreamResponse] | None
    degrade: Callable[[], bool] | None
    relay_http_error: Callable[[urllib.error.HTTPError], None] | None
    accepted: Callable[[], None]


def stream_recovery(exchange: StreamExchange) -> StreamRecovery:
    """Build the bounded stream recovery steps of one exchange."""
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

    can_reopen = exchange.can_reopen()
    will_degrade = can_reopen and exchange.prepare_provider_bound_degradation()
    return StreamRecovery(
        reopen=reopen if can_reopen else None,
        degrade=degrade if will_degrade else None,
        relay_http_error=exchange.relay_degraded_http_error if will_degrade else None,
        accepted=accepted,
    )
