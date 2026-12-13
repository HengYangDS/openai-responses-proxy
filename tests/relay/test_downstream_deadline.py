"""A client that stops reading cannot hold an exchange past its deadline."""

from __future__ import annotations

import io
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler
from typing import TYPE_CHECKING
from typing import override

from openai_responses_proxy.relay import admission
from openai_responses_proxy.relay import downstream
from openai_responses_proxy.relay import exchange as upstream_exchange
from tests.relay.fixtures import LoopbackTransportFixture
from tests.relay.fixtures import request_body
from tests.relay.fixtures import running_proxy
from tests.relay.fixtures import upstream_path
from tests.serving.handoff.fixtures import LIVENESS_SECONDS
from tests.serving.handoff.fixtures import wait_until

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestDownstreamWriteDeadline(LoopbackTransportFixture):
    def test_a_stalled_reader_releases_admission_and_upstream_at_the_deadline(
        self, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(upstream_exchange, "UPSTREAM_TIMEOUT", 1.0)
        delta = b'data: {"type":"response.output_text.delta","delta":"' + b"x" * 65536 + b'"}\n\n'
        held_open = threading.Event()
        body = request_body(stream=True)
        with running_proxy([{"chunks": [delta] * 400, "stall_event": held_open}]) as (
            port,
            received,
        ):
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                # A tiny receive window makes the proxy's writes block once the client stops
                # reading.
                client.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
                client.settimeout(5)
                client.connect(("127.0.0.1", port))
                client.sendall(
                    b"POST %s HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                    b"Content-Type: application/json\r\nContent-Length: %d\r\n\r\n%s"
                    % (upstream_path().encode(), len(body), body)
                )
                assert client.recv(1024).startswith(b"HTTP/1.1 200")
                stopped_reading = time.monotonic()

                released = wait_until(lambda: admission.active_responses() == 0, timeout=4)
                elapsed = time.monotonic() - stopped_reading

                assert released, "the stalled reader still holds its admission slot"
                # The exchange exposes no armed timeout to read here: the refused path either
                # keeps holding its admission slot past wait_until's 4 s or returns, so this bound
                # is the separation between them.
                assert elapsed < LIVENESS_SECONDS
                assert len(received) == 1
            finally:
                held_open.set()
                client.close()


class _WireHandler(BaseHTTPRequestHandler):
    """A handler that writes real HTTP header lines to memory."""

    @override
    def log_message(self, *args: object, **kwargs: object) -> None:
        del args, kwargs


def test_the_proxy_dates_a_relayed_response_whose_upstream_sent_none() -> None:
    handler = object.__new__(_WireHandler)
    handler.request_version = "HTTP/1.1"
    handler.wfile = io.BytesIO()
    downstream.relay_error(handler, 400, {"Content-Type": "application/json"}, b"{}")
    head = handler.wfile.getvalue().split(b"\r\n\r\n", 1)[0].decode().split("\r\n")
    names = [line.split(":", 1)[0].lower() for line in head[1:]]
    assert names.count("date") == 1
    assert names.count("server") == 0
