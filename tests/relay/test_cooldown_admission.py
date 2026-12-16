"""Contracts for cooldown refusals that precede the request body."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.relay import admission
from openai_responses_proxy.relay import cooldown
from openai_responses_proxy.relay import exchange as upstream_exchange
from openai_responses_proxy.relay import responses
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import raw_exchange
from tests.relay.fixtures import running_proxy
from tests.relay.fixtures import upstream_origin
from tests.relay.fixtures import upstream_path

if TYPE_CHECKING:
    from collections.abc import Callable

    from pytest_mock import MockerFixture

_COOLING_REFUSALS = (
    ("provider_unavailable_cooldown", cooldown.unavailable_key, 503),
    ("provider_rate_limit_cooldown", cooldown.rate_limit_key, 429),
)
_IDS = [case[0] for case in _COOLING_REFUSALS]


def _responses_request(*, framed: bool) -> bytes:
    """One Responses request that carries a body, or one whose framing the proxy would refuse."""
    head = b"POST " + upstream_path().encode() + b" HTTP/1.1\r\nHost: 127.0.0.1\r\n"
    if not framed:
        return head + b"Connection: close\r\n\r\n"
    return head + b"Content-Length: 2\r\nConnection: close\r\n\r\n{}"


class CooldownAdmissionTests(InputTransportFixture):
    @pytest.mark.parametrize(("code", "key", "status"), _COOLING_REFUSALS, ids=_IDS)
    def test_a_cooling_origin_refuses_before_the_body_is_read(
        self,
        code: str,
        key: Callable[[str], str],
        status: int,
        *,
        mocker: MockerFixture,
    ) -> None:
        read_body = mocker.patch.object(admission, "read_bounded_body")
        with running_proxy([]) as (port, received):
            cooldown.remember_failure(key(upstream_origin()))
            raw = raw_exchange(port, _responses_request(framed=True))

        head, body = raw.split(b"\r\n\r\n", 1)
        assert f" {status} ".encode() in head.split(b"\r\n", 1)[0]
        assert b"Connection: close" in head
        assert code.encode() in body
        read_body.assert_not_called()
        assert received == []

    @pytest.mark.parametrize(("code", "key", "status"), _COOLING_REFUSALS, ids=_IDS)
    def test_a_body_that_would_fail_framing_meets_the_cooldown_refusal(
        self, code: str, key: Callable[[str], str], status: int
    ) -> None:
        with running_proxy([]) as (port, received):
            cooldown.remember_failure(key(upstream_origin()))
            raw = raw_exchange(port, _responses_request(framed=False))

        head, body = raw.split(b"\r\n\r\n", 1)
        assert f" {status} ".encode() in head.split(b"\r\n", 1)[0]
        assert code.encode() in body
        assert received == []

    @pytest.mark.parametrize(("code", "key", "status"), _COOLING_REFUSALS, ids=_IDS)
    def test_the_refusal_counts_its_hit_and_no_request_record(
        self, code: str, key: Callable[[str], str], status: int
    ) -> None:
        with running_proxy([]) as (port, received):
            cooldown.remember_failure(key(upstream_origin()))
            raw = raw_exchange(port, _responses_request(framed=True))

        counters, classifications = self._status_maps()
        assert counters.get(f"{code}_hits") == 1
        assert counters.get("responses_received", 0) == 0
        assert classifications == {}
        assert f" {status} ".encode() in raw.split(b"\r\n", 1)[0]
        assert received == []

    @pytest.mark.parametrize(("code", "key", "status"), _COOLING_REFUSALS, ids=_IDS)
    def test_a_cooling_origin_still_relays_the_model_catalog(
        self,
        code: str,
        key: Callable[[str], str],
        status: int,
        *,
        mocker: MockerFixture,
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        opened = mocker.patch.object(
            upstream_exchange,
            "open_readonly",
            return_value=DirectResponse(b'{"data":[]}'),
        )
        cooldown.remember_failure(key(upstream_origin()))

        responses.relay(handler, "GET")

        opened.assert_called_once()
        assert handler.statuses == [200]
        assert status not in handler.statuses
        assert code.encode() not in handler.output()
        assert b'{"data":[]}' in handler.output()
