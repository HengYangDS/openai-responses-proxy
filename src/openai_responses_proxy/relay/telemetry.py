"""Secret-free process telemetry and runtime status projection."""

from __future__ import annotations

import json
import threading
import time
from http import HTTPStatus
from typing import TYPE_CHECKING
from typing import Protocol

if TYPE_CHECKING:
    from collections.abc import Mapping


class SanitizationMetrics(Protocol):
    """Replay metrics consumed without coupling telemetry to replay code."""

    @property
    def reasoning_items(self) -> int:
        """Return the number of removed reasoning items."""
        ...

    @property
    def encrypted_blocks(self) -> int:
        """Return the number of removed encrypted content blocks."""
        ...

    @property
    def local_image_items(self) -> int:
        """Return the number of removed local image items."""
        ...


_STARTED_AT = time.time()
_METRICS_LOCK = threading.Lock()
_COUNTERS = {
    "responses_received": 0,
    "responses_completed": 0,
    "provider_rate_limits": 0,
    "provider_rate_limit_cooldown_hits": 0,
    "provider_unavailable_cooldown_hits": 0,
    "streams_completed": 0,
    "streams_incomplete": 0,
    "streams_failed": 0,
    "streams_pre_content_reconnect_attempts": 0,
    "streams_pre_content_exhausted": 0,
    "upstream_outcome_unknown": 0,
    "stream_projection_failures": 0,
    "response_failed_compaction_attempts": 0,
    "response_failed_compaction_accepted": 0,
    "response_failed_dialogue_recovery_attempts": 0,
    "response_failed_dialogue_recovery_accepted": 0,
    "response_failed_recovery_exhausted": 0,
    "input_variant_dialogue_recovery_attempts": 0,
    "input_variant_dialogue_recovery_accepted": 0,
    "input_variant_dialogue_recovery_exhausted": 0,
    "input_capacity_recovery_attempts": 0,
    "input_capacity_recovery_accepted": 0,
    "input_capacity_recovery_rejected": 0,
    "provider_bound_content_recovery_attempts": 0,
    "provider_bound_content_recovery_accepted": 0,
    "encrypted_replayed_reasoning_items_stripped": 0,
    "encrypted_replay_content_blocks_stripped": 0,
    "invalid_responses_success_bodies": 0,
    "unreplayable_images_stripped": 0,
}
_UPSTREAM_CLASSIFICATIONS: dict[str, int] = {}
# The latest failure class and time; empty until a failure is recorded.
_LAST_FAILURE: dict[str, object] = {}


def record_counter(name: str, amount: int = 1) -> None:
    """Record one secret-free runtime counter."""
    with _METRICS_LOCK:
        _COUNTERS[name] = _COUNTERS.get(name, 0) + max(0, amount)


def classify_upstream_failure(
    status_code: int,
    payload: bytes,
    disposition: str,
    *,
    exact: bool,
) -> str:
    """Project an upstream failure into a bounded, secret-free telemetry label."""
    error: object = None
    if status_code == HTTPStatus.BAD_REQUEST:
        try:
            document = json.loads(payload)
        except TypeError, ValueError, RecursionError:
            document = None
        error = document.get("error") if isinstance(document, dict) else None
        if (
            isinstance(error, dict)
            and error.get("type") == "invalid_request_error"
            and error.get("code") == "invalid_encrypted_content"
        ):
            return "provider_bound_encrypted_content"
    blocked = (
        isinstance(error, dict)
        and error.get("type") == "invalid_request_error"
        and error.get("code") == "invalid_prompt"
        and isinstance(error.get("message"), str)
        and error["message"].startswith("Request blocked.")
    )
    special = {
        (True, 400, "", False): "input_variant_validation_error",
        (False, 400, "full", False): "response_failed",
        (False, 400, "full", True): "blocked_invalid_prompt",
    }.get((exact, status_code, disposition, blocked))
    return special or "_".join(filter(None, (f"http_{status_code}", disposition)))


def record_upstream_classification(name: str) -> None:
    """Record a bounded outcome class, never an upstream payload."""
    with _METRICS_LOCK:
        _UPSTREAM_CLASSIFICATIONS[name] = _UPSTREAM_CLASSIFICATIONS.get(name, 0) + 1


def record_failure(classification: str) -> None:
    """Retain only the latest failure class and time, never request data."""
    with _METRICS_LOCK:
        _LAST_FAILURE.clear()
        _LAST_FAILURE.update(classification=classification, at_unix=int(time.time()))


def record_sanitization(metrics: SanitizationMetrics) -> None:
    """Account for replay projection changes without parsing display text."""
    record_counter("encrypted_replayed_reasoning_items_stripped", metrics.reasoning_items)
    record_counter("encrypted_replay_content_blocks_stripped", metrics.encrypted_blocks)
    record_counter("unreplayable_images_stripped", metrics.local_image_items)


def status(
    *,
    release: str,
    serving_payload_sha256: str | None,
    release_receipt_sha256: str | None,
    admission: Mapping[str, object],
    runtime_identity: Mapping[str, object],
    resolver: Mapping[str, object],
) -> dict[str, object]:
    """Return the secret-free telemetry, admission, and process identity."""
    with _METRICS_LOCK:
        counters = dict(sorted(_COUNTERS.items()))
        upstream = dict(sorted(_UPSTREAM_CLASSIFICATIONS.items()))
        last_failure = dict(_LAST_FAILURE) if _LAST_FAILURE else None
    snapshot: dict[str, object] = {
        "release": release,
        "serving_payload_sha256": serving_payload_sha256,
        "release_receipt_sha256": release_receipt_sha256,
        "uptime_seconds": max(0, int(time.time() - _STARTED_AT)),
        "counters": counters,
        "upstream_classifications": upstream,
        "last_failure": last_failure,
        "resolver": dict(resolver),
    }
    snapshot.update(admission)
    snapshot.update(runtime_identity)
    return snapshot


def reset_for_test() -> None:
    """Reset telemetry state for deterministic unit tests."""
    with _METRICS_LOCK:
        for name in _COUNTERS:
            _COUNTERS[name] = 0
        _UPSTREAM_CLASSIFICATIONS.clear()
        _LAST_FAILURE.clear()
