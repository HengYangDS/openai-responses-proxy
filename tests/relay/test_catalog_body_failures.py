"""Model catalog failures after headers: deadline answers and truncation logs."""

from __future__ import annotations

import http.client
import json
import socket
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.relay import exchange as upstream_exchange
from openai_responses_proxy.relay import responses
from openai_responses_proxy.runtime import config
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import TimedResponse
from tests.relay.fixtures import upstream_origin
from tests.relay.fixtures import upstream_path

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestCatalogBodyFailures(InputTransportFixture):
    def test_catalog_deadline_before_commit_answers_with_the_deadline_failure(
        self, *, mocker: MockerFixture
    ) -> None:
        now = [100.0]
        mocker.patch.object(upstream_exchange.time, "monotonic", side_effect=lambda: now[0])
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.5"})
        )
        upstream = TimedResponse(now, [], "application/json")

        def open_catalog(
            _url: str, _method: str, _headers: dict[str, str], *, deadline: float
        ) -> TimedResponse:
            del deadline
            now[0] += 0.6
            return upstream

        opened = mocker.patch.object(upstream_exchange, "open_readonly", side_effect=open_catalog)
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False

        responses.relay(handler, "GET")

        assert handler.statuses == [504]
        assert json.loads(handler.output())["error"]["code"] == "catalog_deadline_exceeded"
        assert upstream.closed
        assert handler.connection.gettimeout() is None
        assert handler.close_connection
        opened.assert_called_once()
        assert self._status_snapshot()["last_failure"]["classification"] == (
            "catalog_deadline_exceeded"
        )

    @pytest.mark.parametrize("reason", ["overflow", "incomplete_read"])
    def test_a_truncated_catalog_body_logs_its_reason(
        self, reason: str, *, mocker: MockerFixture
    ) -> None:
        log = mocker.patch.object(responses.operational_log, "log")
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        if reason == "overflow":
            mocker.patch.object(
                responses,
                "_SETTINGS",
                config.load({"OPENAI_RESPONSES_PROXY_CATALOG_MAX_BYTES": "4096"}),
            )
            upstream: DirectResponse = DirectResponse(b"x" * 4097)
        else:
            upstream = DirectResponse(http.client.IncompleteRead(b"partial"))
        mocker.patch.object(upstream_exchange, "open_readonly", return_value=upstream)

        responses.relay(handler, "GET")

        assert handler.close_connection
        [line] = [
            call.args[0]
            for call in log.call_args_list
            if "event=catalog_body_failed" in call.args[0]
        ]
        assert f"event=catalog_body_failed upstream={upstream_origin()} reason={reason} " in line
        assert line.endswith(f"path={upstream_path('models')}".replace(":", "_"))

    def test_a_catalog_body_ending_before_its_declared_length_logs_the_mismatch(
        self, *, mocker: MockerFixture
    ) -> None:
        log = mocker.patch.object(responses.operational_log, "log")
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        upstream_socket, peer = socket.socketpair()
        with upstream_socket, peer:
            upstream_socket.settimeout(1)
            peer.settimeout(1)
            peer.sendall(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                b"Content-Length: 16\r\n\r\npartial"
            )
            peer.shutdown(socket.SHUT_WR)
            with http.client.HTTPResponse(upstream_socket) as response:
                response.begin()
                mocker.patch.object(upstream_exchange, "open_readonly", return_value=response)

                responses.relay(handler, "GET")

        assert handler.statuses == [200]
        assert handler.output() == b"7\r\npartial\r\n"
        assert handler.close_connection
        [line] = [
            call.args[0]
            for call in log.call_args_list
            if "event=catalog_body_failed" in call.args[0]
        ]
        assert (
            f"event=catalog_body_failed upstream={upstream_origin()} reason=length_mismatch "
            in line
        )
        assert line.endswith(f"path={upstream_path('models')}".replace(":", "_"))
