"""Response-failed retry and pair-safe recovery contracts."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from openai_responses_proxy.protocol.recovery import execution as execution_recovery
from openai_responses_proxy.protocol.replay import projection
from openai_responses_proxy.runtime import config as runtime_config

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable

    import pytest

COMPACTION_BUDGET = runtime_config.DEFAULT_RESPONSE_FAILED_COMPACTION_BUDGET


def _body(input_items: list[object], **extra: object) -> bytes:
    return json.dumps({"input": input_items, **extra}, separators=(",", ":")).encode()


def _message(role: str, content: object) -> dict[str, object]:
    return {"type": "message", "role": role, "content": content}


def _call(kind: str, call_id: str, payload: object) -> dict[str, object]:
    key = "arguments" if kind == "function_call" else "input"
    name = "wait" if kind == "function_call" else "exec"
    return {"type": kind, "call_id": call_id, "name": name, key: payload}


def _output(kind: str, call_id: str, payload: object) -> dict[str, object]:
    return {"type": kind, "call_id": call_id, "output": payload}


class ResponseFailedContracts:
    def test_bounded_recoveries_retain_current_turn_controls(self) -> None:
        catalog = {
            "type": "additional_tools",
            "role": "developer",
            "tools": [{"type": "namespace", "name": "functions", "tools": []}],
        }
        trigger = {"type": "compaction_trigger"}
        latest = _message("user", "latest request")
        raw = _body([catalog, _message("user", "old" + "x" * 10000), latest, trigger])

        compact, compact_metrics = execution_recovery.compact_request(raw, COMPACTION_BUDGET)
        dialogue, dialogue_metrics = execution_recovery.recover_dialogue(raw, COMPACTION_BUDGET)

        assert compact is not None
        assert dialogue is not None
        assert json.loads(compact)["input"] == [catalog, latest, trigger]
        assert json.loads(dialogue)["input"] == [catalog, latest, trigger]
        assert compact_metrics is not None
        assert compact_metrics["removed_inputs"] == 1
        assert compact_metrics["retained_inputs"] == 3
        assert dialogue_metrics is not None
        assert dialogue_metrics["dropped_input_items"] == 1
        assert dialogue_metrics["retained_messages"] == 1

    def test_shrinking_recovery_preserves_an_encrypted_agent_task(self) -> None:
        task = {
            "type": "agent_message",
            "author": "/root",
            "recipient": "/root/reviewer",
            "content": [{"type": "encrypted_content", "encrypted_content": "fixture-task"}],
        }
        raw = _body(
            [
                _message("user", "older " * 200),
                task,
                _message("user", "Continue"),
            ]
        )

        for recover in (execution_recovery.compact_request, execution_recovery.recover_dialogue):
            recovery, metrics = recover(raw, COMPACTION_BUDGET)
            assert recovery is not None
            assert metrics is not None
            assert json.loads(recovery)["input"] == [task, _message("user", "Continue")]

    def test_dialogue_recovery_preserves_current_tool_results_or_refuses_the_budget(self) -> None:
        current = [
            _message("user", "current request"),
            _message("assistant", "calling the required tool"),
            _call("function_call", "current-call", "{}"),
            _output("function_call_output", "current-call", "current result"),
        ]
        raw = _body([_message("user", "old" * 500), *current])

        recovered, metrics = execution_recovery.recover_dialogue(raw, COMPACTION_BUDGET)

        assert recovered is not None
        assert metrics is not None
        assert json.loads(recovered)["input"] == current
        assert execution_recovery.recover_dialogue(raw, 100) == (None, None)

    def assert_rejected(
        self,
        function: Callable[[bytes, int], execution_recovery.Recovery],
        fixtures: Iterable[tuple[bytes, int]],
        subtests: pytest.Subtests,
    ) -> None:
        for raw, budget in fixtures:
            with subtests.test(raw=raw, budget=budget):
                assert function(raw, budget) == (None, None)

    def assert_compacted(
        self, compact: bytes | None, detail: execution_recovery.RecoveryMetrics | None
    ) -> tuple[bytes, execution_recovery.RecoveryMetrics]:
        """Narrow a successful compaction result for contract assertions."""
        assert compact is not None
        assert detail is not None
        return (compact, detail)

    def test_retry_disposition_classifies_gateway_and_terminal_failures(
        self, subtests: pytest.Subtests
    ) -> None:
        cases = (
            (429, b"rate limited", ""),
            (524, b"gateway timeout", "full"),
            (477, b'{"error":"unprocessable"}', ""),
            (477, b'{"error":{"type":"other_gateway","code":"empty_response"}}', ""),
            (400, b'{"error":"not-an-object"}', ""),
            (
                400,
                b'{"error":{"type":"new_api_error","code":"response_failed"}}',
                "full",
            ),
            (418, b"teapot", ""),
            (400, b"invalid_encrypted_content", ""),
            (400, b"could not be verified", ""),
            (
                400,
                (
                    b'{"error":{"message":"Request blocked. (fixture)",'
                    b'"type":"invalid_request_error","code":"invalid_prompt"}}'
                ),
                "full",
            ),
            (
                400,
                b'{"error":{"type":"invalid_request_error","code":"invalid_payload"}}',
                "once",
            ),
            (
                400,
                (
                    b'{"error":{"message":"Encrypted function output content could not be '
                    b'decrypted or decoded. (request id: fixture)","type":"invalid_request_error",'
                    b'"param":"","code":"invalid_encrypted_content"}}'
                ),
                "",
            ),
            (
                400,
                b'{"error":{"type":"invalid_request_error","code":"invalid_encrypted_content"}}',
                "",
            ),
            (
                400,
                b'{"error":{"type":"provider_error","code":"invalid_encrypted_content"}}',
                "",
            ),
        )
        for status, payload, expected in cases:
            with subtests.test(status=status, payload=payload):
                assert execution_recovery.retry_disposition(status, payload) == expected
        assert json.loads(execution_recovery.exhausted_payload(4))["error"]["attempts"] == 4

    def test_recovery_is_not_triggered_by_incidental_error_prose(self) -> None:
        prose_only = (
            b'{"error":{"message":"response_failed and request blocked are documentation text",'
            b'"type":"invalid_request_error","code":"ordinary_error"}}'
        )
        assert execution_recovery.retry_disposition(400, prose_only) == ""

    def test_capacity_recovery_requires_exact_structured_admission(
        self, subtests: pytest.Subtests
    ) -> None:
        error = {
            "type": "invalid_request_error",
            "code": "validation_error",
            "param": "",
            "message": "Input is too long",
        }
        assert (
            execution_recovery.retry_disposition(400, json.dumps({"error": error}).encode())
            == "capacity"
        )
        cases = [
            (413, error),
            (400, {**error, "type": "provider_error"}),
            (400, {**error, "code": "ordinary_error"}),
            (400, {**error, "param": "input"}),
            (400, {**error, "message": "Documentation: Input is too long"}),
            (400, {**error, "message": "Input is too long (request id: contains spaces)"}),
            (400, {**error, "detail": "unproved field"}),
            (400, {key: value for key, value in error.items() if key != "param"}),
        ]
        for status, candidate in cases:
            with subtests.test(status=status, candidate=candidate):
                assert (
                    execution_recovery.retry_disposition(
                        status, json.dumps({"error": candidate}).encode()
                    )
                    == ""
                )

    def test_retry_disposition_refuses_parser_depth_exhaustion(self) -> None:
        payload = b'{"error":' + b"[" * 100_000 + b"0"

        assert execution_recovery.retry_disposition(400, payload) == ""

    def test_response_failed_compaction_keeps_complete_tool_pairs_and_latest_user(self) -> None:
        """Fallback removes historical input without orphaning retained outputs."""
        body = _body(
            [
                _message("user", "old" + "x" * 300000),
                _call("custom_tool_call", "custom-1", "{}"),
                _output("custom_tool_call_output", "custom-1", "y" * 300000),
                _call("function_call", "function-1", "{}"),
                _output("function_call_output", "function-1", "done"),
                _message("user", "latest user context must survive"),
            ],
            prompt_cache_key="cache-key-must-not-reach-the-fallback",
        )
        compact, detail = execution_recovery.compact_request(body, COMPACTION_BUDGET)
        compact, detail = self.assert_compacted(compact, detail)
        assert detail["removed_inputs"] >= 1
        assert len(compact) <= COMPACTION_BUDGET
        obj = json.loads(compact)
        assert obj["store"] is False
        assert "prompt_cache_key" not in obj
        assert obj["input"][-1]["content"] == "latest user context must survive"
        calls = {
            item["call_id"]
            for item in obj["input"]
            if item.get("type") in ("custom_tool_call", "function_call")
        }
        outputs = {
            item["call_id"]
            for item in obj["input"]
            if item.get("type") in ("custom_tool_call_output", "function_call_output")
        }
        assert outputs.issubset(calls)
        assert "function-1" in calls

    def test_response_failed_compaction_never_starts_at_an_orphaned_tool_output(self) -> None:
        body = _body(
            [
                _message("user", "old" + "x" * 10000),
                _call("custom_tool_call", "custom-oversize", "{}"),
                _output("custom_tool_call_output", "custom-oversize", "y" * 600000),
                _message("user", "newest user context"),
            ]
        )
        compact, detail = execution_recovery.compact_request(body, COMPACTION_BUDGET)
        compact, detail = self.assert_compacted(compact, detail)
        assert detail["removed_inputs"] == 3
        obj = json.loads(compact)
        assert obj["input"] == [_message("user", "newest user context")]

    def test_response_failed_compaction_reduces_an_already_sub_budget_failure(self) -> None:
        body = _body(
            [
                _message("user", "old" + "x" * 280000),
                _message("user", "latest user context"),
                _call("custom_tool_call", "latest-call", "{}"),
                _output("custom_tool_call_output", "latest-call", "y" * 180000),
            ],
            prompt_cache_key="stale-full-history-key",
        )
        assert len(body) < COMPACTION_BUDGET
        compact, detail = execution_recovery.compact_request(body, COMPACTION_BUDGET)
        compact, detail = self.assert_compacted(compact, detail)
        assert len(compact) <= len(body) // 2
        assert detail["removed_inputs"] == 1
        assert "prompt_cache_key" not in json.loads(compact)

    def test_response_failed_compaction_measures_utf8_bytes_against_the_budget(self) -> None:
        latest = "最新请求😀" * 20
        body = _body([_message("user", "old" + "x" * 5000), _message("user", latest)])
        retained = {"input": [_message("user", latest)], "store": False}
        expected = json.dumps(retained, ensure_ascii=False, separators=(",", ":")).encode()
        escaped = json.dumps(retained, separators=(",", ":")).encode()
        budget = len(expected) + 16
        assert len(expected) < budget < len(escaped) < len(body) // 2

        compact, detail = execution_recovery.compact_request(body, budget)
        compact, detail = self.assert_compacted(compact, detail)

        assert compact == expected
        assert detail["compact_bytes"] == len(expected)
        assert "budget_met" not in detail
        assert latest.encode() in compact

    def test_recovery_metrics_derive_cache_key_removal_from_the_raw_request(
        self, subtests: pytest.Subtests
    ) -> None:
        items: list[object] = [_message("user", "old" * 500), _message("user", "current request")]
        cases = (
            (_body(items, prompt_cache_key="stale-key"), True),
            (_body(items), False),
        )
        for body, expected in cases:
            with subtests.test(expected=expected):
                compact, compact_metrics = execution_recovery.compact_request(
                    body, COMPACTION_BUDGET
                )
                assert compact is not None
                assert compact_metrics is not None
                assert compact_metrics["prompt_cache_key_removed"] is expected

                dialogue, dialogue_metrics = execution_recovery.recover_dialogue(
                    body, COMPACTION_BUDGET
                )
                assert dialogue is not None
                assert dialogue_metrics is not None
                assert dialogue_metrics["prompt_cache_key_removed"] is expected

    def test_response_failed_compaction_declines_a_body_that_drops_no_input_item(self) -> None:
        items: list[object] = [_message("developer", "策略"), _message("user", "当前请求")]
        bodies = (
            json.dumps({"input": items}, indent=2).encode(),
            json.dumps({"input": items}, ensure_ascii=True, separators=(",", ":")).encode(),
        )
        for body in bodies:
            compact, metrics = execution_recovery.compact_request(body, COMPACTION_BUDGET)
            assert compact is None
            assert metrics is None

    def test_response_failed_compaction_still_recovers_when_an_old_item_is_dropped(self) -> None:
        body = json.dumps(
            {"input": [_message("user", "old context"), _message("user", "当前请求")]},
            ensure_ascii=True,
            separators=(",", ":"),
        ).encode()

        compact, metrics = execution_recovery.compact_request(body, COMPACTION_BUDGET)

        assert compact is not None
        assert metrics is not None
        assert metrics["removed_inputs"] == 1

    def test_recovery_metrics_accept_cache_key_removal_from_the_projection(self) -> None:
        items: list[object] = [_message("user", "old" * 500), _message("user", "current request")]
        raw = _body(items, prompt_cache_key="stale-key")
        sanitized = projection.sanitize_responses_body(raw).body
        assert sanitized is not None

        compact, compact_metrics = execution_recovery.compact_request(
            sanitized, COMPACTION_BUDGET, prompt_cache_key_removed=True
        )
        assert compact is not None
        assert compact_metrics is not None
        assert compact_metrics["prompt_cache_key_removed"] is True

        dialogue, dialogue_metrics = execution_recovery.recover_dialogue(
            sanitized, COMPACTION_BUDGET, prompt_cache_key_removed=True
        )
        assert dialogue is not None
        assert dialogue_metrics is not None
        assert dialogue_metrics["prompt_cache_key_removed"] is True

        _compact, default_metrics = execution_recovery.compact_request(sanitized, COMPACTION_BUDGET)
        assert default_metrics is not None
        assert default_metrics["prompt_cache_key_removed"] is False

    def test_response_failed_compaction_uses_smallest_safe_retention_when_budget_is_impossible(
        self,
    ) -> None:
        body = _body(
            [
                _message("user", "old context"),
                _message("user", "latest user context"),
                _call("custom_tool_call", "latest-call", "{}"),
                _output("custom_tool_call_output", "latest-call", "y" * 220000),
            ]
        )
        compact, detail = execution_recovery.compact_request(body, budget=20000)
        compact, detail = self.assert_compacted(compact, detail)
        assert not detail["budget_met"]
        assert len(compact) < len(body)
        obj = json.loads(compact)
        assert obj["input"][0]["content"] == "latest user context"
        assert projection.sanitize_responses_body(compact).body == compact

    def test_response_failed_compaction_is_a_noop_without_removable_history(self) -> None:
        body = _body(
            [_message("user", "newest user context")],
            tools=[{"type": "function", "name": "huge", "parameters": "x" * 600000}],
            prompt_cache_key="must-remain-on-original-request",
        )
        compact, detail = execution_recovery.compact_request(body, COMPACTION_BUDGET)
        assert compact is None
        assert detail is None
        assert json.loads(body)["prompt_cache_key"] == "must-remain-on-original-request"

    def test_response_failed_compaction_refuses_orphaned_input_before_removal(self) -> None:
        body = _body(
            [
                _message("user", "old" * 1000),
                _output("function_call_output", "missing", "historical output"),
                _message("user", "latest"),
            ]
        )
        assert execution_recovery.compact_request(body, COMPACTION_BUDGET) == (None, None)

    def test_response_failed_dialogue_recovery_keeps_latest_context_without_historical_tools(
        self,
    ) -> None:
        body = _body(
            [
                _message("developer", "old policy"),
                _message("user", "old request"),
                _call("custom_tool_call", "old", "{}"),
                _output("custom_tool_call_output", "old", "old result"),
                _message("developer", "current policy"),
                _message("user", "intermediate request"),
                _call("custom_tool_call", "new", "{}"),
                _output("custom_tool_call_output", "new", "large" + "x" * 100000),
                _message("user", "latest user request"),
            ],
            prompt_cache_key="stale-full-history-key",
        )
        recovery, detail = execution_recovery.recover_dialogue(body, COMPACTION_BUDGET)
        recovery, detail = self.assert_compacted(recovery, detail)
        recovered = json.loads(recovery)
        assert recovered["store"] is False
        assert "prompt_cache_key" not in recovered
        assert recovered["input"] == [
            _message("developer", "current policy"),
            _message("user", "latest user request"),
        ]
        assert detail["dropped_input_items"] == 7
        assert len(recovery) < len(body)

    def test_response_failed_dialogue_recovery_allows_current_user_without_instruction(
        self,
    ) -> None:
        body = _body(
            [
                _message("user", "old request"),
                _message("assistant", "old response"),
                _call("custom_tool_call", "new", "{}"),
                _output("custom_tool_call_output", "new", "large" + "x" * 100000),
                _message("user", "latest user request"),
            ]
        )
        recovery, detail = execution_recovery.recover_dialogue(body, COMPACTION_BUDGET)
        recovery, detail = self.assert_compacted(recovery, detail)
        assert json.loads(recovery)["input"] == [_message("user", "latest user request")]
        assert detail["retained_messages"] == 1

    def test_response_failed_rejects_invalid_compaction_and_recovery_boundaries(
        self, subtests: pytest.Subtests
    ) -> None:
        common = ((b"not-json", 1024), (b"[]", 1024), (b'{"input":[]}', 1024))
        self.assert_rejected(
            execution_recovery.compact_request,
            (*common, (b'{"input":[1,2]}', 1024), (b'{"input":[{},{}]}', 0)),
            subtests,
        )
        valid = _body([_message("user", "old"), _message("user", "current")])
        self.assert_rejected(
            execution_recovery.recover_dialogue,
            (
                *common,
                (
                    b'{"input":[{"type":"message","role":"developer","content":"x"}]}',
                    1024,
                ),
                (valid, 0),
                (valid, 1),
            ),
            subtests,
        )
