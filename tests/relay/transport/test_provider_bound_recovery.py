"""Provider-bound encrypted delegation HTTP recovery contracts."""

from __future__ import annotations

import json
import urllib.error

import pytest

from tests.relay.fixtures import EXACT_ERROR
from tests.relay.fixtures import LoopbackTransportFixture
from tests.relay.fixtures import request
from tests.relay.fixtures import running_proxy


class ProviderBoundHttpRecoveryContracts(LoopbackTransportFixture):
    _ENCRYPTED_REJECTION = (
        b'{"error":{"type":"invalid_request_error","code":"invalid_encrypted_content"}}'
    )
    _STREAM_REFUSAL = b'data: {"type":"error","code":"invalid_encrypted_content"}\n\n'

    @staticmethod
    def _body(*, stream: bool, recovered: bool = False) -> bytes:
        """Return a request whose input-variant recovery keeps the encrypted task when asked."""
        history: list[object] = (
            [
                {"type": "message", "role": "system", "content": "instructions"},
                {"type": "message", "role": "user", "content": "old"},
                {"type": "message", "role": "user", "content": "now"},
            ]
            if recovered
            else []
        )
        return json.dumps(
            {
                "model": "gpt-6-astra",
                "stream": stream,
                "input": [
                    *history,
                    {
                        "type": "agent_message",
                        "author": "/root",
                        "recipient": "/root/reviewer",
                        "content": [
                            {"type": "input_text", "text": "Payload:\n"},
                            {"type": "encrypted_content", "encrypted_content": "task-payload"},
                        ],
                    },
                ],
            },
            separators=(",", ":"),
        ).encode()

    def test_degraded_attempt_refused_in_its_stream_is_not_counted_accepted(self) -> None:
        refused = {"status": 200, "payload": self._STREAM_REFUSAL}

        with (
            running_proxy([(400, self._ENCRYPTED_REJECTION), refused]) as (port, received),
            request(port, self._body(stream=True)) as response,
        ):
            assert response.status == 200
            output = response.read()

        assert len(received) == 2
        assert b"task-payload" in received[0]
        assert b"task-payload" not in received[1]
        assert b"invalid_encrypted_content" in output
        counters, classifications = self._status_maps()
        assert classifications["provider_bound_encrypted_content"] == 2
        assert counters["provider_bound_content_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_accepted"] == 0

    def test_encrypted_refusal_after_input_variant_recovery_is_relayed(self) -> None:
        success = b'{"id":"resp_unrelated","status":"completed","output":[]}'

        with running_proxy(
            [(400, EXACT_ERROR), (400, self._ENCRYPTED_REJECTION), (200, success)]
        ) as (port, received):
            with pytest.raises(urllib.error.HTTPError) as raised:
                request(port, self._body(stream=False, recovered=True))
            with raised.value:
                assert raised.value.code == 400
                assert raised.value.read() == self._ENCRYPTED_REJECTION

        assert len(received) == 2
        assert b"task-payload" in received[0]
        assert b"task-payload" in received[1]
        counters, classifications = self._status_maps()
        assert counters["input_variant_dialogue_recovery_attempts"] == 1
        assert counters["provider_bound_content_recovery_attempts"] == 0
        assert classifications["provider_bound_encrypted_content"] == 1
