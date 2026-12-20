"""Unit contracts for secret-free runtime telemetry."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest

from openai_responses_proxy.protocol.replay.projection import ProjectionMetrics
from openai_responses_proxy.relay import telemetry

ROOT = Path(__file__).resolve().parents[2]


class TelemetryTests:
    def setup_method(self) -> None:
        telemetry.reset_for_test()

    def test_status_composes_structured_metrics_without_retaining_content(self) -> None:
        telemetry.record_counter("responses_received")
        telemetry.record_upstream_classification("validation_error")
        telemetry.record_failure("upstream_transport_error")
        telemetry.record_sanitization(
            ProjectionMetrics(reasoning_items=2, encrypted_blocks=3, local_image_items=4)
        )
        resolver = {"pending": 0, "resolved": 1}
        status = telemetry.status(
            release="1.2.3",
            serving_payload_sha256=None,
            release_receipt_sha256=None,
            admission={"active_responses": 1},
            runtime_identity={"pid": 42},
            resolver=resolver,
        )
        counters = cast("dict[str, int]", status["counters"])
        assert (
            status["release"],
            status["pid"],
            counters["responses_received"],
            counters["encrypted_replayed_reasoning_items_stripped"],
            counters["encrypted_replay_content_blocks_stripped"],
            counters["unreplayable_images_stripped"],
            status["upstream_classifications"],
            status["resolver"],
        ) == ("1.2.3", 42, 1, 2, 3, 4, {"validation_error": 1}, resolver)
        assert "private" not in repr(status).lower()

    @pytest.mark.parametrize(
        ("payload", "expected"),
        [
            pytest.param(
                b'{"error": {"message": "Request blocked. (fixture)", '
                b'"type": "invalid_request_error", "code": "invalid_prompt"}}',
                "blocked_invalid_prompt",
                id="spaced-json",
            ),
            pytest.param(
                b'{"error":{"message":"Request blocked.","type":"invalid_request_error",'
                b'"code":"invalid_prompt"}}',
                "blocked_invalid_prompt",
                id="compact-json",
            ),
            pytest.param(
                b'{"error":{"message":"invalid_prompt request blocked",'
                b'"type":"invalid_request_error","code":"other"}}',
                "response_failed",
                id="prose-only",
            ),
            pytest.param(
                b'{"error":{"message":"Request blocked.","type":"invalid_request_error",'
                b'"code":"invalid_payload"}}',
                "response_failed",
                id="other-code",
            ),
        ],
    )
    def test_blocked_classification_reads_the_structured_error(
        self, payload: bytes, expected: str
    ) -> None:
        assert telemetry.classify_upstream_failure(400, payload, "full", exact=False) == expected
