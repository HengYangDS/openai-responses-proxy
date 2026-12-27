"""Provider-scoped rate-limit transport contracts."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Never

import pytest

from openai_responses_proxy.relay import addressing
from openai_responses_proxy.relay import admission
from openai_responses_proxy.relay import cooldown
from openai_responses_proxy.relay import exchange as upstream_exchange
from openai_responses_proxy.relay import recovery as upstream_recovery
from openai_responses_proxy.relay import responses
from openai_responses_proxy.relay import telemetry
from tests.relay.fixtures import DirectResponse
from tests.relay.fixtures import InputTransportFixture
from tests.relay.fixtures import MemoryHandler
from tests.relay.fixtures import error_body
from tests.relay.fixtures import http_error
from tests.relay.fixtures import request
from tests.relay.fixtures import running_proxy
from tests.relay.fixtures import upstream_origin
from tests.relay.fixtures import upstream_path

if TYPE_CHECKING:
    from pytest_mock import MockerFixture

ROOT = Path(__file__).resolve().parents[2]


class TestRateLimitTransport(InputTransportFixture):
    def test_rate_limit_is_relayed_after_one_upstream_attempt_without_sleep(
        self, *, mocker: MockerFixture
    ) -> None:
        payload = b'{"error":{"message":"provider concurrency limit reached"}}'
        headers = Message()
        headers["Content-Type"] = "application/json; charset=utf-8"
        headers["Retry-After"] = "7"
        headers["X-Request-Id"] = "rate-limit-request"

        def rate_limited(*_args: object, **_kwargs: object) -> Never:
            raise urllib.error.HTTPError(
                "https://upstream.test/v1/responses",
                429,
                "Too Many Requests",
                headers,
                error_body(payload),
            )

        handler = MemoryHandler(json.dumps({"input": []}).encode())
        open_ = mocker.patch.object(upstream_exchange, "urlopen_direct", side_effect=rate_limited)
        sleep = mocker.patch.object(upstream_exchange.time, "sleep", return_value=None)
        responses.relay(handler, "POST")

        assert open_.call_count == 1
        sleep.assert_not_called()
        assert handler.statuses == [429]
        assert handler.output() == payload
        assert ("Retry-After", "7") in handler.sent_headers
        assert ("X-Request-Id", "rate-limit-request") in handler.sent_headers

    def test_rate_limit_contract_holds_across_real_loopback_http(self) -> None:
        payload = b'{"error":{"message":"provider concurrency limit reached"}}'
        with running_proxy([(429, payload)]) as (port, received):
            with pytest.raises(urllib.error.HTTPError) as raised:
                request(port, json.dumps({"input": []}).encode())
            with raised.value as error:
                assert error.code == 429
                assert error.read() == payload

        assert len(received) == 1

    def test_rate_limit_cooldown_is_origin_scoped_and_skips_upstream(
        self, *, mocker: MockerFixture
    ) -> None:
        payload = b'{"error":{"message":"provider concurrency limit reached"}}'
        first = MemoryHandler(json.dumps({"input": []}).encode())
        second = MemoryHandler(json.dumps({"input": []}).encode())
        other = MemoryHandler(json.dumps({"input": []}).encode(), path=upstream_path(base="/b/v1"))
        open_ = mocker.patch.object(
            upstream_exchange,
            "urlopen_direct",
            side_effect=[
                http_error(429, "Too Many Requests", payload),
                DirectResponse(b'{"id":"resp_other","status":"completed"}'),
            ],
        )
        responses.relay(first, "POST")
        responses.relay(second, "POST")
        responses.relay(other, "POST")

        assert open_.call_count == 2
        assert first.statuses == [429]
        assert second.statuses == [429]
        assert b"provider_rate_limit_cooldown" in second.output()
        assert ("Retry-After", "5") in second.sent_headers
        assert other.statuses == [200]
        assert other.output() == b'{"id":"resp_other","status":"completed"}'

    def test_rate_limit_cooldown_rejects_before_lifecycle_admission(
        self, *, mocker: MockerFixture
    ) -> None:
        cooldown.remember_failure(
            cooldown.rate_limit_key(upstream_origin()),
            cooldown_seconds=5,
        )
        handler = MemoryHandler(json.dumps({"input": []}).encode())
        admit = mocker.patch.object(admission, "admit_response")
        open_ = mocker.patch.object(upstream_exchange, "urlopen_direct")
        responses.relay(handler, "POST")

        admit.assert_not_called()
        open_.assert_not_called()
        assert handler.statuses == [429]
        assert b"provider_rate_limit_cooldown" in handler.output()

    def test_direct_relay_handles_large_request_and_cooldown(
        self, *, mocker: MockerFixture
    ) -> None:
        body = json.dumps({"input": "x" * 400_000}).encode()
        handler = MemoryHandler(body)
        mocker.patch.object(
            upstream_exchange,
            "urlopen_direct",
            return_value=DirectResponse(b'{"id":"resp_large","status":"completed"}'),
        )
        responses.relay(handler, "POST")
        assert handler.statuses == [200]

        admission.reset_for_test()
        telemetry.reset_for_test()
        cooldown.reset_for_test()
        body = json.dumps({"input": []}).encode()
        handler = MemoryHandler(body)
        mocker.patch.object(cooldown, "remaining", return_value=1.0)
        responses.relay(handler, "POST")
        assert handler.statuses == [503]
        assert b"provider_unavailable_cooldown" in handler.output()

    def test_direct_relay_exhausts_transport_retries(self, *, mocker: MockerFixture) -> None:
        body = json.dumps({"input": []}).encode()
        handler = MemoryHandler(body)
        admission.reset_for_test()
        telemetry.reset_for_test()
        cooldown.reset_for_test()
        open_ = mocker.patch.object(
            upstream_exchange,
            "urlopen_direct",
            side_effect=OSError("fixture transport failure"),
        )
        sleep = mocker.patch.object(upstream_exchange.time, "sleep", return_value=None)
        responses.relay(handler, "POST")

        assert open_.call_count == upstream_exchange._MAX_ATTEMPTS
        assert sleep.call_count == upstream_exchange._MAX_ATTEMPTS - 1
        assert handler.statuses == [502]
        assert b"upstream_transport_error" in handler.output()

    def test_direct_transport_terminal_branches_emit_bounded_results(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        exchange = upstream_exchange.Exchange(
            handler=handler,
            method="POST",
            request_id=1,
            body=b'{"input":"current"}',
            url="https://upstream.invalid/v1/responses",
            headers={},
            target=addressing.Target(
                "https://upstream.invalid/v1", "responses", "https://upstream.invalid/v1/responses"
            ),
            recovery=upstream_recovery.RecoverySession(b'{"input":"current"}'),
        )

        sleep = mocker.patch.object(upstream_exchange.time, "sleep", return_value=None)
        assert upstream_exchange._transport_error(exchange, OSError("private"), 0) == "retry"
        sleep.assert_called_once()

        outcome = upstream_exchange._transport_error(exchange, OSError("private"), 3)
        assert outcome == "terminal"
        assert handler.statuses == [502]
        assert b"upstream_transport_error" in handler.output()

    def test_compaction_stage_keeps_the_retry_backoff_index_at_zero(
        self, *, mocker: MockerFixture
    ) -> None:
        handler = MemoryHandler()
        exchange = upstream_exchange.Exchange(
            handler=handler,
            method="POST",
            request_id=1,
            body=b'{"input":"current"}',
            url="https://upstream.invalid/v1/responses",
            headers={},
            target=addressing.Target(
                "https://upstream.invalid/v1", "responses", "https://upstream.invalid/v1/responses"
            ),
            recovery=upstream_recovery.RecoverySession(
                b'{"input":"current"}', response_failed_stages=1
            ),
        )
        sleep = mocker.patch.object(upstream_exchange.time, "sleep", return_value=None)

        assert upstream_exchange._transport_error(exchange, OSError("private"), 1) == "retry"
        error = http_error(503, "unavailable", b'{"error":{"code":"overloaded"}}')
        assert upstream_exchange._http_error(exchange, error, 1) == "retry"

        assert [item.args for item in sleep.call_args_list] == [
            (upstream_exchange._BACKOFFS[0],),
            (upstream_exchange._BACKOFFS[0],),
        ]
