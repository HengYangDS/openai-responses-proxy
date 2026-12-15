"""Contracts for cooldown refusals that precede the request body."""

from __future__ import annotations

from openai_responses_proxy.relay import cooldown
from tests.relay.fixtures import raw_exchange
from tests.relay.fixtures import running_proxy
from tests.relay.fixtures import upstream_origin
from tests.relay.fixtures import upstream_path


class CooldownAdmissionTests:
    def setup_method(self) -> None:
        cooldown.reset_for_test()

    def test_a_cooling_origin_refuses_before_the_body_is_read(self) -> None:
        with running_proxy([]) as (port, received):
            cooldown.remember_failure(cooldown.unavailable_key(upstream_origin()))
            raw = raw_exchange(
                port,
                b"POST "
                + upstream_path().encode()
                + b" HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n",
            )

        assert b" 503 " in raw.split(b"\r\n", 1)[0]
        assert b"provider_unavailable_cooldown" in raw
        assert received == []
