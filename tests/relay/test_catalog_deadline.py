"""Model catalog requests: one bounded deadline, exact byte limits and owned response release."""

from __future__ import annotations

import http.client
import json
import socket
import socketserver
import threading
import time
import urllib.error
from typing import TYPE_CHECKING
from typing import Literal
from typing import Never
from typing import cast
from typing import override

import pytest

from openai_responses_proxy.relay import exchange as upstream_exchange
from openai_responses_proxy.relay import responses
from openai_responses_proxy.relay import upstream as upstream_transport
from openai_responses_proxy.runtime import config
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import TimedResponse
from tests.relay.fixtures import http_error
from tests.relay.fixtures import proxy_path
from tests.relay.fixtures import upstream_path
from tests.serving.handoff.fixtures import LIVENESS_SECONDS
from tests.serving.handoff.fixtures import ScriptedUpstream
from tests.serving.handoff.fixtures import proxy_is_up

if TYPE_CHECKING:
    import io
    from http.server import BaseHTTPRequestHandler

    from pytest_mock import MockerFixture


class TestCatalogDeadline(InputTransportFixture):
    @pytest.mark.parametrize("deadline", [100.0, 99.0], ids=["at-expiry", "after-expiry"])
    def test_expired_catalog_budget_never_starts_upstream_lookup(
        self, deadline: float, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(time, "monotonic", return_value=100.0)
        opened = mocker.patch.object(upstream_exchange, "urlopen_direct")

        with pytest.raises(upstream_transport.ExchangeDeadlineError):
            upstream_exchange.open_readonly(
                "https://upstream.test/models", "GET", {}, deadline=deadline
            )

        opened.assert_not_called()

    def test_catalog_stalled_native_writer_cannot_hold_upstream_past_the_deadline(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        upstream = DirectResponse(*([b"x" * 8192] * 32))
        closed = mocker.spy(upstream, "close")
        mocker.patch.object(upstream_exchange, "urlopen_direct", return_value=upstream)
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.04"})
        )
        # The exchange's clock moves only when the upstream read spends 0.01 s of the 0.04 s
        # budget, so the remaining budget at the first write is exactly 0.03 s whatever the
        # runner's speed. The armed write timeout itself still blocks in real time.
        now = [100.0]
        mocker.patch.object(time, "monotonic", side_effect=lambda: now[0])
        scripted_read = upstream.read1

        def read_spending_budget(amount: int = -1) -> bytes:
            now[0] += 0.01
            return scripted_read(amount)

        mocker.patch.object(upstream, "read1", side_effect=read_spending_budget)
        connection, peer = socket.socketpair()
        write_timeouts: list[float | None] = []

        class RecordedWrites:
            """Record the timeout the connection carries at each write, then delegate."""

            def __init__(self, stream: io.BufferedIOBase) -> None:
                self._stream = stream

            def write(self, data: bytes) -> int:
                write_timeouts.append(connection.gettimeout())
                size: int = self._stream.write(data)
                return size

            def __getattr__(self, name: str) -> object:
                return getattr(self._stream, name)

        class StalledWriter(socketserver.StreamRequestHandler):
            @override
            def handle(self) -> None:
                handler.connection = self.connection
                handler.wfile = cast("io.BufferedIOBase", RecordedWrites(self.wfile))
                responses.relay(handler, "GET")

        with connection, peer:
            connection.settimeout(0.3)
            connection.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
            peer.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
            with socketserver.TCPServer(("127.0.0.1", 0), StalledWriter) as native_server:
                started = time.perf_counter()

                StalledWriter(connection, ("127.0.0.1", 0), native_server)

                assert time.perf_counter() - started < LIVENESS_SECONDS
                assert handler.statuses == [200]
                assert handler.close_connection
                # The peer reads nothing, so the first chunk's write is the one that stalls. It is
                # armed with what is left of the budget after the read, neither the connection's
                # own 0.3 s nor a fresh 0.04 s, and the exchange restores 0.3 s when it ends.
                assert write_timeouts == [pytest.approx(0.03)], (
                    f"the stalled write was armed with {write_timeouts} of a 0.04s budget"
                )
                assert connection.gettimeout() == 0.3
                closed.assert_called_once_with()
        assert connection.fileno() == peer.fileno() == -1

    def test_catalog_late_header_transport_failure_has_a_deadline_verdict(
        self, *, mocker: MockerFixture
    ) -> None:
        now = [100.0]
        mocker.patch.object(time, "monotonic", side_effect=lambda: now[0])
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.5"})
        )

        def open_headers(
            _request: object, timeout: float, *, deadline: float | None = None
        ) -> Never:
            del timeout, deadline
            now[0] += 0.6
            raise OSError("private expired transport error")

        opened = mocker.patch.object(upstream_exchange, "urlopen_direct", side_effect=open_headers)
        handler = MemoryHandler(path=upstream_path("models"))

        responses.relay(handler, "GET")

        assert handler.statuses == [504]
        assert json.loads(handler.output())["error"]["code"] == "catalog_deadline_exceeded"
        assert b"private" not in handler.output()
        opened.assert_called_once()

    def test_catalog_local_failure_writer_has_a_finite_recovery_budget(
        self, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(time, "monotonic", return_value=100.0)
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.04"})
        )
        opened = mocker.patch.object(
            upstream_exchange, "urlopen_direct", side_effect=OSError("private transport")
        )
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        observed = []

        def write(_payload: object) -> Never:
            observed.append(handler.connection.gettimeout())
            raise TimeoutError("private downstream timeout")

        mocker.patch.object(handler.wfile, "write", side_effect=write)

        responses.relay(handler, "GET")

        assert handler.statuses == [502]
        assert observed == [pytest.approx(0.04)]
        assert handler.connection.gettimeout() is None
        assert handler.close_connection
        opened.assert_called_once()

    @pytest.mark.parametrize("phase", ["headers", "body"])
    @pytest.mark.parametrize("status", [200, 403])
    def test_catalog_native_framing_cannot_renew_its_deadline(
        self, phase: Literal["headers", "body"], status: int, *, mocker: MockerFixture
    ) -> None:
        upstream = ScriptedUpstream()
        release = threading.Event()
        finished = threading.Event()

        def slow_framing(handler: BaseHTTPRequestHandler) -> None:
            try:
                prefix = f"HTTP/1.1 {status} Reply\r\n".encode()
                prefix += (
                    b"X-Progress: "
                    if phase == "headers"
                    else b"Transfer-Encoding: chunked\r\nContent-Type: application/json\r\n\r\n"
                    b"4\r\nkeep\r\n2;progress="
                )
                handler.connection.sendall(prefix)
                for _ in range(16):
                    if release.wait(timeout=0.08):
                        return
                    handler.connection.sendall(b"x")
                handler.connection.sendall(
                    b"\r\nContent-Length: 0\r\n\r\n"
                    if phase == "headers"
                    else b"\r\n{}\r\n0\r\n\r\n"
                )
            finally:
                finished.set()

        upstream.push(slow_framing)
        upstream_base = upstream.base_url() + "/v1"
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.25"})
        )
        handler = MemoryHandler(path=proxy_path(upstream_base, "models"))
        handler.close_connection = False
        upstream.start()
        try:
            started = time.monotonic()

            responses.relay(handler, "GET")

            assert time.monotonic() - started < LIVENESS_SECONDS
            if phase == "headers":
                assert handler.statuses == [504]
                assert json.loads(handler.output())["error"]["code"] == "catalog_deadline_exceeded"
            else:
                assert handler.statuses == [status]
                assert handler.output() == b"4\r\nkeep\r\n"
                assert handler.close_connection
            assert len(upstream.received) == 1
            assert self._status_snapshot()["active_responses"] == 0
        finally:
            release.set()
            upstream.close()
            assert finished.wait(timeout=2)
            assert not upstream.thread.is_alive()
            assert not proxy_is_up(upstream.port)

    @pytest.mark.parametrize("status", [200, 403])
    def test_catalog_body_cannot_refund_time_spent_acquiring_headers(
        self, status: int, *, mocker: MockerFixture
    ) -> None:
        now = [100.0]
        mocker.patch.object(upstream_exchange.time, "monotonic", side_effect=lambda: now[0])
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.5"})
        )
        upstream = TimedResponse(now, [b"private-body"] * 3, "application/json")
        upstream.status = status

        def open_headers(
            _request: object, timeout: float, *, deadline: float | None = None
        ) -> TimedResponse:
            del timeout, deadline
            now[0] += 0.4
            if status >= 400:
                raise urllib.error.HTTPError(
                    "https://upstream.test/models", status, "denied", upstream.headers, upstream
                )
            return upstream

        opened = mocker.patch.object(upstream_exchange, "urlopen_direct", side_effect=open_headers)
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False

        responses.relay(handler, "GET")

        assert handler.statuses == [status]
        assert handler.output() == b""
        assert handler.close_connection
        assert upstream.closed
        opened.assert_called_once()
        assert now[0] <= 100.5
        assert self._status_snapshot()["active_responses"] == 0

    @pytest.mark.parametrize("status", [200, 403])
    def test_catalog_headers_arriving_after_expiry_cannot_commit(
        self, status: int, *, mocker: MockerFixture
    ) -> None:
        now = [100.0]
        mocker.patch.object(upstream_exchange.time, "monotonic", side_effect=lambda: now[0])
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.5"})
        )
        upstream = TimedResponse(now, [], "application/json")

        def open_headers(
            _request: object, timeout: float, *, deadline: float | None = None
        ) -> TimedResponse:
            del timeout, deadline
            now[0] += 0.6
            if status >= 400:
                raise urllib.error.HTTPError(
                    "https://upstream.test/models", status, "denied", upstream.headers, upstream
                )
            return upstream

        opened = mocker.patch.object(upstream_exchange, "urlopen_direct", side_effect=open_headers)
        handler = MemoryHandler(path=upstream_path("models"))

        responses.relay(handler, "GET")

        assert handler.statuses == [504]
        assert json.loads(handler.output())["error"]["code"] == "catalog_deadline_exceeded"
        assert upstream.closed
        opened.assert_called_once()

    def test_catalog_writes_spend_the_remaining_deadline_and_restore_the_socket(
        self, *, mocker: MockerFixture
    ) -> None:
        now = [100.0]
        mocker.patch.object(upstream_exchange.time, "monotonic", side_effect=lambda: now[0])
        mocker.patch.object(
            responses, "_SETTINGS", config.load({"OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT": "0.5"})
        )
        upstream = TimedResponse(now, [b"keep", b"late"], "application/json")
        mocker.patch.object(upstream_exchange, "urlopen_direct", return_value=upstream)
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        original_write = handler.wfile.write
        budgets = []

        def write(payload: bytes) -> int:
            budget = handler.connection.gettimeout()
            budgets.append(budget)
            if budget is not None and budget < 0.2 - 1e-9:
                now[0] += budget
                raise TimeoutError("private downstream timeout")
            now[0] += 0.2
            return original_write(payload)

        mocker.patch.object(handler.wfile, "write", side_effect=write)

        responses.relay(handler, "GET")

        assert handler.statuses == [200]
        assert handler.output() == b"4\r\nkeep\r\n"
        assert handler.close_connection
        assert budgets == [pytest.approx(0.3)]
        assert handler.connection.gettimeout() is None
        assert upstream.closed


class TestCatalogTransport(InputTransportFixture):
    @pytest.mark.parametrize(
        ("stage", "failure"),
        [
            ("headers", BrokenPipeError()),
            ("headers", ConnectionResetError()),
            ("headers", RuntimeError("private header failure")),
            ("body", BrokenPipeError()),
            ("read", OSError("private upstream failure")),
        ],
    )
    @pytest.mark.parametrize("status", [200, 403])
    def test_catalog_failure_closes_the_real_upstream_response(
        self, stage: str, failure: Exception, status: int, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        upstream_socket, peer = socket.socketpair()
        with upstream_socket, peer:
            upstream_socket.settimeout(1)
            peer.settimeout(1)
            peer.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 32768)
            peer.sendall(
                f"HTTP/1.1 {status} Reply\r\nContent-Type: application/json\r\n".encode()
                + b"Content-Length: 9000\r\n\r\n"
                + b"x" * 9000
            )
            with http.client.HTTPResponse(upstream_socket) as response:
                response.begin()
                opened_response = (
                    urllib.error.HTTPError(
                        "https://upstream.test/models", status, "denied", response.headers, response
                    )
                    if status >= 400
                    else response
                )
                closed = mocker.spy(opened_response, "close")
                opened = mocker.patch.object(
                    upstream_exchange, "open_readonly", return_value=opened_response
                )
                match stage:
                    case "headers":
                        mocker.patch.object(handler, "end_headers", side_effect=failure)
                    case "body":
                        mocker.patch.object(handler.wfile, "write", side_effect=failure)
                    case "read":
                        mocker.patch.object(opened_response, "read1", side_effect=failure)
                    case _:
                        raise AssertionError(f"unexpected stage {stage}")

                responses.relay(handler, "GET")

                assert response.isclosed()
                closed.assert_called_once_with()
                assert handler.statuses == [status]
                assert handler.close_connection
                assert not handler.output().endswith(b"0\r\n\r\n")
                assert b"private" not in handler.output()
                opened.assert_called_once()
                counters, classifications = self._status_maps()
                assert counters.get("responses_received", 0) == 0
                assert classifications == {}

    @pytest.mark.parametrize("status", [200, 403])
    @pytest.mark.parametrize("overflow", [False, True], ids=["exact-limit", "over-limit"])
    def test_catalog_byte_limit_preserves_only_admitted_bytes(
        self, status: int, *, overflow: bool, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        mocker.patch.object(
            responses,
            "_SETTINGS",
            config.load({"OPENAI_RESPONSES_PROXY_CATALOG_MAX_BYTES": "4096"}),
        )
        payload = b"x" * (4096 + overflow)
        upstream_socket, peer = socket.socketpair()
        with upstream_socket, peer:
            upstream_socket.settimeout(1)
            peer.settimeout(1)
            peer.sendall(
                (
                    f"HTTP/1.1 {status} Reply\r\nContent-Type: application/json\r\n"
                    f"Content-Length: {len(payload)}\r\n\r\n"
                ).encode()
                + payload
            )
            with http.client.HTTPResponse(upstream_socket) as upstream:
                upstream.begin()
                response = (
                    urllib.error.HTTPError(
                        "https://upstream.test/models", status, "denied", upstream.headers, upstream
                    )
                    if status >= 400
                    else upstream
                )
                opened = mocker.patch.object(
                    upstream_exchange,
                    "urlopen_direct",
                    side_effect=response if isinstance(response, urllib.error.HTTPError) else None,
                    return_value=response,
                )
                closed = mocker.spy(response, "close")

                responses.relay(handler, "GET")

                assert upstream.isclosed()
                closed.assert_called_once_with()

        assert handler.statuses == [status]
        assert handler.output() == b"1000\r\n" + b"x" * 4096 + b"\r\n" + (
            b"" if overflow else b"0\r\n\r\n"
        )
        assert handler.close_connection is overflow
        opened.assert_called_once()
        assert self._status_snapshot()["active_responses"] == 0

    @pytest.mark.parametrize(
        ("body", "length", "expected", "disconnected"),
        [
            (b"", 0, b"0\r\n\r\n", False),
            (b"complete", 8, b"8\r\ncomplete\r\n0\r\n\r\n", False),
            (b"partial", 16, b"7\r\npartial\r\n", True),
        ],
        ids=["empty", "complete", "truncated"],
    )
    def test_catalog_terminates_only_a_complete_upstream_body(
        self,
        body: bytes,
        length: int,
        expected: bytes,
        *,
        disconnected: bool,
        mocker: MockerFixture,
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        handler.close_connection = False
        upstream_socket, peer = socket.socketpair()
        with upstream_socket, peer:
            upstream_socket.settimeout(1)
            peer.settimeout(1)
            peer.sendall(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                + f"Content-Length: {length}\r\n\r\n".encode()
                + body
            )
            peer.shutdown(socket.SHUT_WR)
            with http.client.HTTPResponse(upstream_socket) as response:
                response.begin()
                closed = mocker.spy(response, "close")
                mocker.patch.object(upstream_exchange, "open_readonly", return_value=response)

                responses.relay(handler, "GET")

                assert response.isclosed()
                closed.assert_called_once_with()

        assert handler.statuses == [200]
        assert handler.output() == expected
        assert handler.close_connection is disconnected
        counters, classifications = self._status_maps()
        assert counters.get("responses_completed", 0) == 0
        assert classifications == {}

    def test_catalog_log_failure_still_releases_the_owned_response(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler(path=upstream_path("models"))
        upstream = http_error(403, "denied", b"private-body")
        opened = mocker.patch.object(upstream_exchange, "urlopen_direct", side_effect=upstream)
        closed = mocker.spy(upstream, "close")
        mocker.patch.object(
            responses.operational_log, "log", side_effect=OSError("disk unavailable")
        )

        with pytest.raises(OSError, match="disk unavailable"):
            responses.relay(handler, "GET")

        assert upstream.fp.closed
        closed.assert_called_once_with()
        opened.assert_called_once()
        assert handler.statuses == []
