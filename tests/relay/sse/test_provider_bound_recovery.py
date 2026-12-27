"""Provider-bound encrypted delegation stream recovery contracts."""

from __future__ import annotations

import json
import urllib.error
from email.message import Message
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.relay import addressing
from openai_responses_proxy.relay import downstream
from openai_responses_proxy.relay import exchange as upstream_exchange
from openai_responses_proxy.relay import operational_log
from openai_responses_proxy.relay import recovery as upstream_recovery
from openai_responses_proxy.relay import sse
from openai_responses_proxy.relay import upstream as upstream_transport
from tests.relay.fixtures import EXACT_ERROR
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import FakeExchange
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import request
from tests.relay.fixtures import running_proxy

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


class ProviderBoundStreamRecoveryContracts(InputTransportFixture):
    _REFUSAL = b'data: {"type":"error","code":"invalid_encrypted_content"}\n\n'
    _FAILED_REFUSAL = (
        b'data: {"type":"response.failed","response":{"error":'
        b'{"code":"invalid_encrypted_content"}}}\n\n'
    )
    _COMPLETED = b'data: {"type":"response.completed"}\n\n'
    _CREATED = b'data: {"type":"response.created"}\n\n'
    _ENCRYPTED_REJECTION = (
        b'{"error":{"type":"invalid_request_error","code":"invalid_encrypted_content"}}'
    )

    @staticmethod
    def _request_body() -> bytes:
        return json.dumps(
            {
                "model": "gpt-6-astra",
                "stream": True,
                "input": [
                    {
                        "type": "agent_message",
                        "author": "/root",
                        "recipient": "/root/reviewer",
                        "content": [
                            {"type": "input_text", "text": "Payload:\n"},
                            {"type": "encrypted_content", "encrypted_content": "task-payload"},
                        ],
                    }
                ],
            },
            separators=(",", ":"),
        ).encode()

    @classmethod
    def _recovered_body(cls) -> bytes:
        """A body whose input-variant recovery keeps the encrypted task of the current turn."""
        body = json.loads(cls._request_body())
        body["input"] = [
            {"type": "message", "role": "system", "content": "instructions"},
            {"type": "message", "role": "user", "content": "old"},
            {"type": "message", "role": "user", "content": "now"},
            *body["input"],
        ]
        return json.dumps(body, separators=(",", ":")).encode()

    def test_precommit_encrypted_refusal_degrades_once_and_relays_the_degraded_stream(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock(return_value=DirectResponse(self._CREATED + self._COMPLETED))
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(self._CREATED + self._REFUSAL),
        )

        assert result["attempts"] == 2
        degrade.assert_called_once_with()
        reopen.assert_called_once_with(100.0 + sse.UPSTREAM_TIMEOUT)
        output = handler.output()
        assert b"invalid_encrypted_content" not in output
        assert output.count(b"response.completed") == 1
        _counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 1

    def test_response_failed_encrypted_refusal_degrades_once(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock(return_value=DirectResponse(self._CREATED + self._COMPLETED))
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(self._CREATED + self._FAILED_REFUSAL),
        )

        assert result["attempts"] == 2
        degrade.assert_called_once_with()
        output = handler.output()
        assert b"invalid_encrypted_content" not in output
        assert output.count(b"response.completed") == 1

    def test_encrypted_refusal_after_commit_is_relayed_without_degrade(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock()
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)
        written = b'data: {"type":"response.output_text.delta","delta":"hi"}\n\n'

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(written + self._REFUSAL),
        )

        assert result["attempts"] == 1
        degrade.assert_not_called()
        reopen.assert_not_called()
        output = handler.output()
        assert b"response.output_text.delta" in output
        assert b"invalid_encrypted_content" in output
        counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 1
        assert counters["provider_bound_content_recovery_attempts"] == 0

    def test_degraded_stream_refused_again_is_relayed_with_two_attempts(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock(return_value=DirectResponse(self._CREATED + self._REFUSAL))
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(self._CREATED + self._REFUSAL),
        )

        assert result["attempts"] == 2
        degrade.assert_called_once_with()
        reopen.assert_called_once()
        output = handler.output()
        assert output.count(b"invalid_encrypted_content") == 1

    def test_loopback_encrypted_refusal_degrades_the_request_and_relays_the_stream(self) -> None:
        request_body = self._request_body()
        refused = {"status": 200, "payload": self._CREATED + self._REFUSAL}
        completed = {"status": 200, "payload": self._CREATED + self._COMPLETED}

        with (
            running_proxy([refused, completed]) as (port, received),
            request(port, request_body) as response,
        ):
            assert response.status == 200
            output = response.read()

        assert len(received) == 2
        assert b"task-payload" in received[0]
        assert b"task-payload" not in received[1]
        degraded = json.loads(received[1])
        assert degraded["input"] == [
            {
                "type": "message",
                "role": "assistant",
                "content": (
                    '{"type":"agent_message","author":"/root","recipient":"/root/reviewer"}'
                    "\nPayload:\n"
                    "[opaque provider content omitted: not portable across providers]"
                ),
                "phase": "commentary",
            }
        ]
        assert b"response.completed" in output
        assert b"invalid_encrypted_content" not in output
        counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 1
        assert counters["provider_bound_content_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_accepted"] == 1

    def test_reconnected_encrypted_refusal_degrades_once(self, *, mocker: MockerFixture) -> None:
        handler = MemoryHandler()
        failed = (
            b'data: {"type":"response.failed","response":{"error":{"code":"server_error"}}}\n\n'
        )
        reopen = mocker.Mock(
            side_effect=[
                DirectResponse(self._CREATED + self._REFUSAL),
                DirectResponse(self._CREATED + self._COMPLETED),
            ]
        )
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "sleep", return_value=None)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(failed),
        )

        assert result["attempts"] == 3
        degrade.assert_called_once_with()
        assert reopen.call_count == 2
        output = handler.output()
        assert b"invalid_encrypted_content" not in output
        assert output.count(b"response.completed") == 1

    def test_degraded_attempt_refused_over_http_is_relayed(self) -> None:
        request_body = self._request_body()
        refused = {"status": 200, "payload": self._CREATED + self._REFUSAL}

        with running_proxy([refused, (400, self._ENCRYPTED_REJECTION)]) as (port, received):
            with pytest.raises(urllib.error.HTTPError) as raised:
                request(port, request_body)
            with raised.value:
                assert raised.value.code == 400
                assert raised.value.read() == self._ENCRYPTED_REJECTION

        assert len(received) == 2
        assert b"task-payload" in received[0]
        assert b"task-payload" not in received[1]
        counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 2
        assert counters["provider_bound_content_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_accepted"] == 0

    def test_degraded_reopen_http_error_logs_the_relayed_status(
        self, tmp_path: Path, *, mocker: MockerFixture
    ) -> None:
        log_path = tmp_path / "proxy.log"
        mocker.patch.object(operational_log, "LOG_PATH", str(log_path))
        mocker.patch.object(operational_log.sys.stderr, "write")
        refused = {"status": 200, "payload": self._CREATED + self._REFUSAL}

        with running_proxy([refused, (400, self._ENCRYPTED_REJECTION)]) as (port, _received):
            operational_log.LOG_PATH = str(log_path)
            with pytest.raises(urllib.error.HTTPError) as raised:
                request(port, self._request_body())
            with raised.value:
                assert raised.value.code == 400

        text = log_path.read_text(encoding="utf-8")
        events = [
            line for line in text.splitlines() if "event=sse_degraded_reopen_http_error" in line
        ]
        assert len(events) == 1
        assert "status=400" in events[0]
        assert f"bytes={len(self._ENCRYPTED_REJECTION)}" in events[0]
        assert "task-payload" not in text

    def test_unreadable_degraded_reopen_error_body_closes_the_connection(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        exchange = upstream_exchange.Exchange(
            handler,
            "POST",
            1,
            b"{}",
            "https://upstream.test/v1/responses",
            {},
            target=addressing.Target(
                "https://upstream.test/v1", "responses", "https://upstream.test/v1/responses"
            ),
            recovery=upstream_recovery.RecoverySession(b"{}"),
        )
        logger = mocker.patch.object(operational_log, "log")
        mocker.patch.object(upstream_transport, "read_body", side_effect=OSError("private"))
        relayed = mocker.patch.object(downstream, "relay_error")
        error = urllib.error.HTTPError(
            "https://upstream.test/v1/responses", 400, "Bad Request", Message(), None
        )

        exchange.relay_degraded_http_error(error)

        assert handler.close_connection
        relayed.assert_not_called()
        message = logger.call_args.args[0]
        assert "event=sse_degraded_reopen_error_body_unreadable" in message
        assert "private" not in message

    def test_degraded_stream_refused_again_is_not_counted_accepted(self) -> None:
        request_body = self._request_body()
        refused = {"status": 200, "payload": self._CREATED + self._REFUSAL}

        with (
            running_proxy([refused, refused]) as (port, received),
            request(port, request_body) as response,
        ):
            assert response.status == 200
            output = response.read()

        assert len(received) == 2
        assert output.count(b"invalid_encrypted_content") == 1
        counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 2
        assert counters["provider_bound_content_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_accepted"] == 0

    def test_degraded_attempt_that_fails_to_open_counts_two_attempts(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock(side_effect=OSError("private"))
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            FakeExchange(
                handler, 1, reopen=reopen, degrade=degrade, deadline=100.0 + sse.UPSTREAM_TIMEOUT
            ),
            DirectResponse(self._CREATED + self._REFUSAL),
        )

        assert result["pre_content_exhausted"]
        assert result["attempts"] == 2
        assert handler.output() == b""

    def test_expired_deadline_skips_the_degraded_attempt(self, *, mocker: MockerFixture) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock()
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(
            sse,
            "_read_one_stream",
            return_value={
                "terminal": "error",
                "events": 1,
                "wrote_downstream": False,
                "detail": "error",
                "error": None,
                "provider_bound_refusal": True,
            },
        )
        mocker.patch.object(sse.time, "monotonic", side_effect=[sse.UPSTREAM_TIMEOUT])

        result = sse.relay(
            FakeExchange(handler, 1, reopen=reopen, degrade=degrade, deadline=sse.UPSTREAM_TIMEOUT),
            DirectResponse(),
        )

        stream = result["result"]
        assert stream is not None
        assert stream["detail"] == "deadline"
        degrade.assert_not_called()
        reopen.assert_not_called()

    def test_encrypted_refusal_after_input_variant_recovery_is_relayed(self) -> None:
        refused = {"status": 200, "payload": self._CREATED + self._REFUSAL}

        with (
            running_proxy([(400, EXACT_ERROR), refused]) as (port, received),
            request(port, self._recovered_body()) as response,
        ):
            assert response.status == 200
            output = response.read()

        assert len(received) == 2
        assert b"invalid_encrypted_content" in output
        counters, _classifications = self._status_maps()
        assert counters["input_variant_dialogue_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_attempts"] == 0
