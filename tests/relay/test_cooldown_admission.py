"""Contracts for cooldown refusals that precede the request body."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.relay import admission
from openai_responses_proxy.relay import cooldown
from openai_responses_proxy.relay import telemetry
from tests.relay.fixtures import raw_exchange
from tests.relay.fixtures import running_proxy
from tests.relay.fixtures import upstream_origin
from tests.relay.fixtures import upstream_path

if TYPE_CHECKING:
    from collections.abc import Callable

    from pytest_mock import MockerFixture

_COOLING_REFUSALS = {
    "provider_unavailable_cooldown": (cooldown.unavailable_key, 503),
    "provider_rate_limit_cooldown": (cooldown.rate_limit_key, 429),
}


class CooldownAdmissionTests:
    def setup_method(self) -> None:
        cooldown.reset_for_test()
        telemetry.reset_for_test()

    @pytest.mark.parametrize(
        ("key", "status"),
        _COOLING_REFUSALS.values(),
        ids=_COOLING_REFUSALS,
    )
    def test_a_cooling_origin_refuses_before_the_body_is_read(
        self, key: Callable[[str], str], status: int, *, mocker: MockerFixture
    ) -> None:
        read_body = mocker.patch.object(admission, "read_bounded_body")
        with running_proxy([]) as (port, received):
            cooldown.remember_failure(key(upstream_origin()))
            raw = raw_exchange(
                port,
                b"POST "
                + upstream_path().encode()
                + b" HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 2\r\n"
                b"Connection: close\r\n\r\n{}",
            )

        head, body = raw.split(b"\r\n\r\n", 1)
        assert f" {status} ".encode() in head.split(b"\r\n", 1)[0]
        assert b"Connection: close" in head
        assert b"_cooldown" in body
        read_body.assert_not_called()
        assert received == []
