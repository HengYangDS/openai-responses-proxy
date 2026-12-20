"""Listener bindings, request routing and connection lifetime contracts."""

from __future__ import annotations

import dataclasses
import socket
import threading
import time
from email.message import Message
from typing import TYPE_CHECKING
from typing import override

import pytest

from openai_responses_proxy.relay import admission
from openai_responses_proxy.relay import responses
from openai_responses_proxy.relay import upstream
from openai_responses_proxy.serving import control
from openai_responses_proxy.serving import server

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def test_server_bindings_are_required_and_immutable(*, mocker: MockerFixture) -> None:
    bindings = server.Bindings(
        control=control.Bindings(mocker.Mock(return_value={}), mocker.Mock()),
        server_version="dmx/test",
    )
    attribute = "server_version"
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(bindings, attribute, "dmx/other")


def test_server_routes_each_method_to_one_owner(
    subtests: pytest.Subtests, *, mocker: MockerFixture
) -> None:
    handler = object.__new__(server.Handler)
    bindings = control.Bindings(mocker.Mock(return_value={}), mocker.Mock())
    handler.server = mocker.Mock(
        bindings=server.Bindings(control=bindings, server_version="dmx/test")
    )
    handler.client_address = ("127.0.0.1", 51234)
    handler.headers = Message()
    handler.headers["Host"] = "127.0.0.1:8792"
    # The handoff route also carries the stamp of the accept of the request's connection.
    handler.connection = mocker.sentinel.connection
    accepted_at = handler.server.accepted_at.return_value
    handoff = mocker.patch.object(control, "prepare_handoff")
    status = mocker.patch.object(control, "send_status")
    relay = mocker.patch.object(responses, "relay")
    for method, path, owner, arguments in (
        ("do_POST", "/control/handoff", handoff, (bindings,)),
        ("do_POST", "/control/drain", relay, ("POST",)),
        ("do_POST", "/v1/responses", relay, ("POST",)),
        ("do_GET", "/healthz", status, (bindings,)),
        ("do_GET", "/v1/responses", relay, ("GET",)),
        ("do_DELETE", "/control/drain", relay, ("DELETE",)),
        ("do_DELETE", "/v1/responses/resp", relay, ("DELETE",)),
        ("do_PATCH", "/v1/responses/resp", relay, ("PATCH",)),
        ("do_PUT", "/v1/responses", relay, ("PUT",)),
    ):
        with subtests.test(method=method, path=path):
            for candidate in (handoff, status, relay):
                candidate.reset_mock()
            handler.path = path
            getattr(handler, method)()
            if owner is handoff:
                owner.assert_called_once_with(handler, *arguments, accepted_at=accepted_at)
                handler.server.accepted_at.assert_called_once_with(mocker.sentinel.connection)
            else:
                owner.assert_called_once_with(handler, *arguments)


def test_server_hardening_and_handoff_listener_adoption(*, mocker: MockerFixture) -> None:
    connection = mocker.Mock()
    server._disable_nagle(connection)
    connection.setsockopt.assert_called_once_with(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    connection.setsockopt.side_effect = OSError
    server._disable_nagle(connection)
    mocker.patch.object(socket, "getfqdn", side_effect=AssertionError("DNS lookup"))
    created = server.ResilientProxyServer(
        ("127.0.0.1", 0), server.Handler, mocker.sentinel.bindings
    )
    try:
        assert created.server_name == "127.0.0.1"
        assert created.server_port == created.server_address[1]
    finally:
        created.server_close()
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    mocker.patch.object(socket, "getfqdn", side_effect=AssertionError("DNS lookup"))
    adopted = server.server_from_listener(listener, mocker.sentinel.bindings)
    assert adopted.socket is listener
    assert adopted.server_address == listener.getsockname()
    assert adopted.server_name == "127.0.0.1"
    assert adopted.server_port == adopted.server_address[1]
    adopted.server_close()


def test_server_tracks_handlers_and_classifies_disconnects(*, mocker: MockerFixture) -> None:
    proxy = object.__new__(server.ResilientProxyServer)
    process = mocker.patch("http.server.ThreadingHTTPServer.process_request_thread")
    begin = mocker.patch.object(server.admission, "begin_handler")
    end = mocker.patch.object(server.admission, "end_handler")
    server.ResilientProxyServer.process_request_thread(proxy, None, None)
    process.assert_called_once_with(None, None)
    begin.assert_not_called()
    end.assert_not_called()
    process.side_effect = RuntimeError
    with pytest.raises(RuntimeError):
        server.ResilientProxyServer.process_request_thread(proxy, None, None)
    begin.assert_not_called()
    end.assert_not_called()
    log = mocker.patch.object(server.operational_log, "log")
    mocker.patch.object(server.sys, "exception", return_value=BrokenPipeError("private-client"))
    server.ResilientProxyServer.handle_error(proxy, None, None)
    log.assert_called_once_with("event=client_closed_mid_request exception=BrokenPipeError")
    fallback = mocker.patch("http.server.ThreadingHTTPServer.handle_error")
    mocker.patch.object(server.sys, "exception", return_value=RuntimeError("failed"))
    server.ResilientProxyServer.handle_error(proxy, None, None)
    fallback.assert_called_once()


def test_idle_timeout_closes_only_before_a_request_line(*, mocker: MockerFixture) -> None:
    handler = object.__new__(server.Handler)
    handler.connection = mocker.Mock()
    handler.close_connection = False
    handler.raw_requestline = b""
    mocker.patch.object(
        server.BaseHTTPRequestHandler,
        "handle_one_request",
        side_effect=TimeoutError,
    )
    end = mocker.patch.object(server.admission, "end_handler")

    handler.handle_one_request()

    assert handler.close_connection is True
    handler.connection.settimeout.assert_called_once_with(server.IDLE_KEEPALIVE_TIMEOUT_SECONDS)
    end.assert_not_called()

    handler.connection.reset_mock()
    handler.raw_requestline = b"GET / HTTP/1.1\r\n"
    with pytest.raises(TimeoutError):
        handler.handle_one_request()
    assert handler.raw_requestline == b""
    end.assert_not_called()


def test_parse_request_keeps_the_idle_timeout_until_the_headers_are_read(
    *, mocker: MockerFixture
) -> None:
    handler = object.__new__(server.Handler)
    handler.connection = mocker.Mock()
    handler._handler_counted = False
    order: list[str] = []
    handler.connection.settimeout.side_effect = lambda value: order.append(f"settimeout:{value}")
    mocker.patch.object(
        server.BaseHTTPRequestHandler,
        "parse_request",
        side_effect=lambda: order.append("parse") or True,
    )
    mocker.patch.object(
        server.admission, "begin_handler", side_effect=lambda: order.append("begin")
    )

    assert server.Handler.parse_request(handler) is True

    assert order == ["parse", "settimeout:None", "begin"]
    assert handler._handler_counted is True


def test_idle_keepalive_connection_times_out_quietly_without_holding_the_handler_count(
    *, mocker: MockerFixture
) -> None:
    admission.reset_for_test()
    observed: dict[str, object] = {}

    class ProbeHandler(server.Handler):
        @override
        def do_GET(self) -> None:
            observed["timeout"] = self.connection.gettimeout()
            observed["active"] = admission.active_handlers()
            body = b"{}"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    bindings = server.Bindings(
        control=control.Bindings(mocker.Mock(return_value={}), mocker.Mock()),
        server_version="dmx/test",
    )
    mocker.patch.object(server, "IDLE_KEEPALIVE_TIMEOUT_SECONDS", 0.2)
    log = mocker.patch.object(server.operational_log, "log")
    listener = server.ResilientProxyServer(("127.0.0.1", 0), ProbeHandler, bindings)
    thread = threading.Thread(target=listener.serve_forever, daemon=True)
    thread.start()
    try:
        port = listener.server_address[1]
        with socket.create_connection(("127.0.0.1", port), timeout=5) as client:
            client.sendall(b"GET /healthz HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
            response = b""
            while b"\r\n\r\n{}" not in response:
                chunk = client.recv(4096)
                assert chunk
                response += chunk
            assert observed == {"timeout": None, "active": 1}
            deadline = time.monotonic() + 2
            while admission.active_handlers() != 0 and time.monotonic() < deadline:
                time.sleep(0.01)
            assert admission.active_handlers() == 0
            client.settimeout(2)
            assert client.recv(1024) == b""
    finally:
        listener.shutdown()
        listener.server_close()
        thread.join(timeout=5)
        admission.reset_for_test()
    log.assert_not_called()


def test_the_serve_loop_expires_idle_upstream_connections(*, mocker: MockerFixture) -> None:
    """Idle upstream connections close on time even when no request arrives."""
    expire = mocker.patch.object(upstream, "expire_idle_connections")
    listener = object.__new__(server.ResilientProxyServer)
    listener.service_actions()
    expire.assert_called_once_with()
