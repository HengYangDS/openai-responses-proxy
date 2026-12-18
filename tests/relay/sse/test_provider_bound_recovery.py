"""Provider-bound encrypted delegation stream recovery contracts."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from openai_responses_proxy.relay import sse
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import request
from tests.relay.fixtures import running_proxy

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class ProviderBoundStreamRecoveryContracts(InputTransportFixture):
    _REFUSAL = b'data: {"type":"error","code":"invalid_encrypted_content"}\n\n'
    _FAILED_REFUSAL = (
        b'data: {"type":"response.failed","response":{"error":'
        b'{"code":"invalid_encrypted_content"}}}\n\n'
    )
    _COMPLETED = b'data: {"type":"response.completed"}\n\n'
    _CREATED = b'data: {"type":"response.created"}\n\n'

    def test_precommit_encrypted_refusal_degrades_once_and_relays_the_degraded_stream(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        reopen = mocker.Mock(return_value=DirectResponse(self._CREATED + self._COMPLETED))
        degrade = mocker.Mock(return_value=True)
        mocker.patch.object(sse.time, "monotonic", return_value=100.0)

        result = sse.relay(
            handler,
            DirectResponse(self._CREATED + self._REFUSAL),
            "/v1/responses",
            1,
            reopen=reopen,
            degrade=degrade,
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
            handler,
            DirectResponse(self._CREATED + self._FAILED_REFUSAL),
            "/v1/responses",
            1,
            reopen=reopen,
            degrade=degrade,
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
            handler,
            DirectResponse(written + self._REFUSAL),
            "/v1/responses",
            1,
            reopen=reopen,
            degrade=degrade,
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
            handler,
            DirectResponse(self._CREATED + self._REFUSAL),
            "/v1/responses",
            1,
            reopen=reopen,
            degrade=degrade,
        )

        assert result["attempts"] == 2
        degrade.assert_called_once_with()
        reopen.assert_called_once()
        output = handler.output()
        assert output.count(b"invalid_encrypted_content") == 1

    def test_loopback_encrypted_refusal_degrades_the_request_and_relays_the_stream(self) -> None:
        request_body = json.dumps(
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
