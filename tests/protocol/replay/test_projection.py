"""Provider-portable request projection contracts."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING
from typing import cast

import pytest

from openai_responses_proxy.protocol.recovery import input as recovery
from openai_responses_proxy.protocol.replay import projection as rewrite
from tests.protocol.replay.fixtures import body as _body

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def _request_body(input_items: object, **extra: object) -> bytes:
    return _body({"input": input_items, **extra})


class RequestSanitizationContracts:
    def test_strips_reasoning_and_encrypted(self) -> None:
        body = _request_body(
            [
                {"type": "reasoning", "encrypted_content": "gAAAA_secret"},
                {"type": "message", "role": "user", "content": "hello"},
            ],
            include=["reasoning.encrypted_content", "other"],
        )
        _projection = rewrite.sanitize_responses_body(body)
        out = _projection.body
        _ = _projection.diagnostic()
        obj = json.loads(cast("bytes", out))
        assert obj["input"] == [{"type": "message", "role": "user", "content": "hello"}]
        assert "reasoning.encrypted_content" not in obj["include"]

    def test_preserves_native_agent_message_and_removes_reasoning(self) -> None:
        body = json.dumps(
            {
                "input": [
                    {"type": "reasoning", "encrypted_content": "gAAAA_replay_only"},
                    {
                        "type": "agent_message",
                        "author": "agent",
                        "recipient": "user",
                        "content": [
                            {"type": "input_text", "text": "reply"},
                            {
                                "type": "encrypted_content",
                                "encrypted_content": "required_agent_message_payload",
                            },
                        ],
                    },
                ],
                "include": ["reasoning.encrypted_content", "other"],
            }
        ).encode()
        _projection = rewrite.sanitize_responses_body(body)
        out = _projection.body
        note = _projection.diagnostic()
        obj = json.loads(cast("bytes", out))
        assert len(obj["input"]) == 1
        agent = obj["input"][0]
        assert agent == json.loads(body)["input"][1]
        assert "required_agent_message_payload" in cast("bytes", out).decode()
        assert "encrypted_blocks=0" in note
        assert "reasoning_items=1" in note
        assert "reasoning.encrypted_content" not in obj["include"]

    def test_rejects_malformed_agent_ciphertext_instead_of_partial_delivery(self) -> None:
        body = json.dumps(
            {
                "input": [
                    {
                        "type": "agent_message",
                        "author": "agent",
                        "recipient": "user",
                        "content": [
                            {"type": "input_text", "text": "before"},
                            {"type": "encrypted_content"},
                            {
                                "type": "encrypted_content",
                                "encrypted_content": "valid_required_payload",
                            },
                            {"type": "input_text", "text": "after"},
                        ],
                    }
                ]
            }
        ).encode()
        _projection = rewrite.sanitize_responses_body(body)
        out = _projection.body
        note = _projection.diagnostic()
        assert out is None
        assert note == "rejected invalid_encrypted_content"

    def test_rejects_unknown_fields_that_resemble_encrypted_content(self) -> None:
        body = json.dumps(
            {
                "input": [
                    {
                        "type": "custom_tool_call",
                        "payload": {"type": "encrypted_content"},
                    }
                ]
            }
        ).encode()
        _projection = rewrite.sanitize_responses_body(body)
        out = _projection.body
        note = _projection.diagnostic()
        assert out is None
        assert note == "rejected unknown_call_field"

    def test_fail_closed_on_non_json(self) -> None:
        raw = b"not json at all"
        _projection = rewrite.sanitize_responses_body(raw)
        out = _projection.body
        note = _projection.diagnostic()
        assert out is None
        assert note == "rejected invalid_json"

    def test_json_parser_depth_failure_is_structural_rejection(self) -> None:
        raw = b'{"input":"private-current-prompt","metadata":' + b"[" * 100_000 + b"0"
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is None
        assert projection.diagnostic() == "rejected invalid_json"
        assert recovery.diagnose(raw).first_incompatible_reason == "invalid_json"

    @pytest.mark.parametrize("number", [b"NaN", b"Infinity", b"-Infinity", b"1e9999", b"-1e9999"])
    @pytest.mark.parametrize("store", [b"", b',"store":false'])
    def test_nonfinite_numbers_fail_closed_before_projection(
        self, number: bytes, store: bytes
    ) -> None:
        raw = b'{"input":"private-current-prompt","temperature":' + number + store + b"}"
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is None
        assert projection.diagnostic() == "rejected invalid_json"
        assert recovery.diagnose(raw).first_incompatible_reason == "invalid_json"

    def test_nested_nonfinite_number_is_rejected_even_in_removed_provider_state(self) -> None:
        raw = b'{"input":"current","previous_response_id":{"nested":[NaN]},"store":false}'
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is None
        assert projection.diagnostic() == "rejected invalid_json"

    def test_finite_json_numbers_preserve_clean_request_bytes(self) -> None:
        raw = (
            b'{ "input" : "current", "store" : false, "temperature" : 0.5, '
            b'"metadata" : {"numbers":[0,-0.0,1e308,1e-320],"text":"NaN Infinity"} }'
        )
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body == raw
        assert projection.diagnostic() == "clean portable_replay"

    def test_finite_json_numbers_survive_request_normalization(self) -> None:
        raw = b'{"input":"current","temperature":0.5,"metadata":{"numbers":[0,-0.0,1e308,1e-320]}}'
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is not None
        assert json.loads(projection.body) == {
            "input": "current",
            "store": False,
            "temperature": 0.5,
            "metadata": {"numbers": [0, -0.0, 1e308, 1e-320]},
        }

    @pytest.mark.parametrize("selector", [[], {}])
    @pytest.mark.parametrize(
        ("item", "field", "reason"),
        [
            (
                {"type": "message", "role": "user", "content": "private-current-prompt"},
                "role",
                "invalid_message_role",
            ),
            (
                {"type": "message", "role": "assistant", "content": "private-current-prompt"},
                "phase",
                "invalid_message_phase",
            ),
            (
                {
                    "type": "agent_message",
                    "author": "/root",
                    "recipient": "/root/child",
                    "content": "private-current-prompt",
                },
                "phase",
                "invalid_agent_phase",
            ),
            (
                {"type": "local_shell_call", "call_id": "call-1", "action": {"type": "exec"}},
                "status",
                "invalid_local_shell_call",
            ),
        ],
    )
    def test_nonstring_replay_selectors_have_one_bounded_rejection(
        self, selector: object, item: dict[str, object], field: str, reason: str
    ) -> None:
        raw = _request_body([{**item, field: selector}])
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is None
        assert projection.diagnostic() == f"rejected {reason}"
        assert recovery.diagnose(raw).first_incompatible_reason == reason
        assert "private-current-prompt" not in projection.diagnostic()

    def test_fail_closed_on_json_values_that_are_not_response_objects(
        self, subtests: pytest.Subtests
    ) -> None:
        for raw in (b"[]", b"null", b'"text"'):
            with subtests.test(raw=raw):
                _projection = rewrite.sanitize_responses_body(raw)
                out = _projection.body
                note = _projection.diagnostic()
                assert out is None
                assert note == "rejected request_not_object"

    def test_request_sanitizer_fails_closed_when_mutation_cannot_be_serialized(
        self, *, mocker: MockerFixture
    ) -> None:
        raw = (
            b'{"input":[{"type":"reasoning","encrypted_content":"opaque"},'
            b'{"type":"message","role":"user","content":"continue"}]}'
        )
        serializer = mocker.Mock(side_effect=TypeError("unsupported"))
        mocker.patch.object(
            rewrite,
            "json",
            SimpleNamespace(
                loads=json.loads, dumps=serializer, JSONDecodeError=json.JSONDecodeError
            ),
        )
        _projection = rewrite.sanitize_responses_body(raw)
        out = _projection.body
        note = _projection.diagnostic()
        assert out is None
        assert note == "rejected serialization_failed"
        serializer.assert_called_once()

    def test_deep_request_fails_closed(self) -> None:
        nested = '{"x":' * 496 + "0" + "}" * 496
        raw = ('{"input":[{"type":"message","role":"user","content":' + nested + "}]}").encode()
        projection = rewrite.sanitize_responses_body(raw)
        assert projection.body is None
        assert projection.diagnostic().startswith("rejected ")


def test_replay_projection_returns_structured_metrics() -> None:
    result = rewrite.sanitize_responses_body(
        json.dumps(
            {
                "store": True,
                "previous_response_id": "rs_private",
                "input": [
                    {"type": "reasoning", "encrypted_content": "private"},
                    {"type": "message", "role": "user", "content": "hello"},
                ],
            }
        ).encode()
    )
    assert isinstance(result, rewrite.ProjectionResult)
    assert result.status == "projected"
    assert result.metrics.reasoning_items == 1
    assert result.metrics.provider_bindings == 1
    assert "private" not in result.diagnostic()


def test_projection_result_reports_whether_the_original_carried_prompt_cache_key() -> None:
    items = [{"type": "message", "role": "user", "content": "hello"}]
    with_key = rewrite.sanitize_responses_body(
        json.dumps({"input": items, "prompt_cache_key": "stale-key"}).encode()
    )
    without_key = rewrite.sanitize_responses_body(
        json.dumps({"input": items, "store": False}).encode()
    )

    assert with_key.status == "projected"
    assert with_key.prompt_cache_key_removed is True
    assert without_key.status == "clean"
    assert without_key.prompt_cache_key_removed is False


class DegradedAgentProjectionContracts:
    _HEADER = '{"type":"agent_message","author":"/root","recipient":"/root/reviewer"}'
    _MARKER = "[opaque provider content omitted: not portable across providers]"

    @staticmethod
    def _body(item: object) -> bytes:
        return json.dumps({"input": [item]}, separators=(",", ":")).encode()

    def test_degraded_projection_replaces_ciphertext_with_marker_after_visible_text(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [
                {"type": "input_text", "text": "Message Type: NEW_TASK\nPayload:\n"},
                {"type": "encrypted_content", "encrypted_content": "task-payload"},
            ],
        }
        result = rewrite.sanitize_responses_body(self._body(item), degrade_encrypted_agents=True)
        assert result.status == "projected"
        out = cast("bytes", result.body)
        assert b"task-payload" not in out
        assert json.loads(out)["input"] == [
            {
                "type": "message",
                "role": "assistant",
                "content": (self._HEADER + "\nMessage Type: NEW_TASK\nPayload:\n" + self._MARKER),
                "phase": "commentary",
            }
        ]
        assert result.metrics.encrypted_blocks == 1
        assert result.metrics.omission_markers == 1
        assert result.metrics.changed_items == 1

    def test_degraded_projection_puts_marker_after_header_without_visible_text(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [{"type": "encrypted_content", "encrypted_content": "task-payload"}],
        }
        result = rewrite.sanitize_responses_body(self._body(item), degrade_encrypted_agents=True)
        out = cast("bytes", result.body)
        assert b"task-payload" not in out
        assert json.loads(out)["input"] == [
            {
                "type": "message",
                "role": "assistant",
                "content": self._HEADER + "\n" + self._MARKER,
                "phase": "commentary",
            }
        ]
        assert result.metrics.omission_markers == 1

    def test_degraded_projection_handles_root_ciphertext(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "phase": "final_answer",
            "content": "Payload:\n",
            "encrypted_content": "task-payload",
        }
        result = rewrite.sanitize_responses_body(self._body(item), degrade_encrypted_agents=True)
        out = cast("bytes", result.body)
        assert b"task-payload" not in out
        assert json.loads(out)["input"] == [
            {
                "type": "message",
                "role": "assistant",
                "content": self._HEADER + "\nPayload:\n" + self._MARKER,
                "phase": "final_answer",
            }
        ]
        assert result.metrics.encrypted_blocks == 1
        assert result.metrics.omission_markers == 1

    def test_default_projection_preserves_encrypted_task(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [
                {"type": "input_text", "text": "Message Type: NEW_TASK\nPayload:\n"},
                {"type": "encrypted_content", "encrypted_content": "task-payload"},
            ],
        }
        result = rewrite.sanitize_responses_body(self._body(item))
        assert json.loads(cast("bytes", result.body))["input"] == [item]
        assert result.metrics.omission_markers == 0

    def test_degraded_projection_is_idempotent(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [
                {"type": "input_text", "text": "Payload:\n"},
                {"type": "encrypted_content", "encrypted_content": "task-payload"},
            ],
        }
        first = rewrite.sanitize_responses_body(self._body(item), degrade_encrypted_agents=True)
        first_body = cast("bytes", first.body)
        second = rewrite.sanitize_responses_body(first_body, degrade_encrypted_agents=True)
        assert second.body == first_body
        assert second.metrics.omission_markers == 0

    def test_default_projection_keeps_phase_before_content_in_envelope(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [{"type": "input_text", "text": "done"}],
        }
        result = rewrite.sanitize_responses_body(self._body(item))
        projected = json.loads(cast("bytes", result.body))["input"][0]
        assert list(projected.keys()) == ["type", "role", "phase", "content"]
        assert projected["phase"] == "commentary"

    def test_degraded_projection_replaces_every_encrypted_task(self) -> None:
        items = [
            {
                "type": "agent_message",
                "author": "/root",
                "recipient": f"/root/worker-{index}",
                "content": [{"type": "encrypted_content", "encrypted_content": f"task-{index}"}],
            }
            for index in range(2)
        ]
        body = json.dumps({"input": items}, separators=(",", ":")).encode()
        result = rewrite.sanitize_responses_body(body, degrade_encrypted_agents=True)
        out = cast("bytes", result.body)
        assert json.loads(out) == {
            "input": [
                {
                    "type": "message",
                    "role": "assistant",
                    "phase": "commentary",
                    "content": json.dumps(
                        {
                            "type": "agent_message",
                            "author": "/root",
                            "recipient": f"/root/worker-{index}",
                        },
                        separators=(",", ":"),
                    )
                    + "\n"
                    + self._MARKER,
                }
                for index in range(2)
            ],
            "store": False,
        }
        assert result.metrics.encrypted_blocks == 2
        assert result.metrics.omission_markers == 2

    def test_degraded_projection_still_rejects_malformed_ciphertext(self) -> None:
        item = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [{"type": "encrypted_content"}],
        }
        result = rewrite.sanitize_responses_body(self._body(item), degrade_encrypted_agents=True)
        assert result.body is None
        assert result.reason == "invalid_encrypted_content"
