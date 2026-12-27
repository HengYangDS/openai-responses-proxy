"""Recovery attempt state and bounded recovery decisions of one upstream exchange."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from dataclasses import field
from http import HTTPStatus

from openai_responses_proxy.protocol.recovery import execution as execution_recovery
from openai_responses_proxy.protocol.recovery import input as input_recovery
from openai_responses_proxy.protocol.replay import items as item_policy
from openai_responses_proxy.protocol.replay import projection as replay_projection
from openai_responses_proxy.relay import telemetry
from openai_responses_proxy.runtime import config as runtime_config

_SETTINGS = runtime_config.load()
RESPONSE_FAILED_COMPACTION_BUDGET = _SETTINGS.response_failed_compaction_budget
RESPONSE_FAILED_MAX_STAGES = _SETTINGS.response_failed_max_stages
RESPONSE_FAILED_DIALOGUE_SLOTS = 1
INPUT_VARIANT_DIALOGUE_SLOTS = 1
PROVIDER_BOUND_DEGRADATION_SLOTS = 1

Log = Callable[[str, str], None]


@dataclass(slots=True)
class RecoverySession:
    """One exchange's attempt body and bounded recovery state."""

    attempt_body: bytes = b""
    input_dependencies: item_policy.InputDependencies = field(
        default_factory=item_policy.InputDependencies
    )
    prompt_cache_key_removed: bool = False
    response_failed_stages: int = 0
    used_response_failed_compaction: bool = False
    compact_metrics: execution_recovery.RecoveryMetrics | None = None
    used_response_failed_dialogue: bool = False
    dialogue_metrics: execution_recovery.RecoveryMetrics | None = None
    used_input_variant_dialogue: bool = False
    input_variant_metrics: input_recovery.RecoveryMetrics | None = None
    used_capacity_recovery: bool = False
    used_provider_bound_degradation: bool = False
    _provider_bound_body: tuple[bytes, int] | None = field(default=None, repr=False)

    def accepted(self, log: Log) -> None:
        """Record the response-failure recovery strategy accepted upstream."""
        if self.used_capacity_recovery:
            telemetry.record_counter("input_capacity_recovery_accepted")
            log("input_capacity_recovery_accepted", "")
            return
        if self.used_input_variant_dialogue:
            return
        if self.used_response_failed_dialogue and self.dialogue_metrics is not None:
            telemetry.record_counter("response_failed_dialogue_recovery_accepted")
            m = self.dialogue_metrics
            log(
                "response_failed_dialogue_recovery_accepted",
                f"bytes={m['original_bytes']}->{m['recovery_bytes']} "
                f"retained_messages={m['retained_messages']} "
                f"dropped_input_items={m['dropped_input_items']} "
                f"pair_safe_stages={self.response_failed_stages} ",
            )
        elif self.used_response_failed_compaction and self.compact_metrics is not None:
            telemetry.record_counter("response_failed_compaction_accepted")
            m = self.compact_metrics
            log(
                "response_failed_compact_recovery_accepted",
                f"bytes={m['original_bytes']}->{m['compact_bytes']} "
                f"removed_inputs={m['removed_inputs']} retained_inputs={m['retained_inputs']} ",
            )

    def input_variant_accepted(self, log: Log) -> None:
        """Record an input-variant dialogue recovery accepted upstream."""
        if not (self.used_input_variant_dialogue and self.input_variant_metrics):
            return
        telemetry.record_counter("input_variant_dialogue_recovery_accepted")
        m = self.input_variant_metrics
        log(
            "input_variant_dialogue_recovery_accepted",
            f"bytes={m.original_bytes}->{m.recovery_bytes} "
            f"retained_messages={m.retained_messages} "
            f"dropped_input_items={m.dropped_input_items} ",
        )

    def input_variant_exhausted(self, log: Log, detail: str) -> None:
        """Record exhausted input-variant recovery with bounded diagnostic detail."""
        telemetry.record_counter("input_variant_dialogue_recovery_exhausted")
        telemetry.record_failure("input_variant_dialogue_recovery_exhausted")
        log("input_variant_dialogue_recovery_exhausted", detail)

    def prepare_provider_bound_degradation(self) -> bool:
        """Project a degraded attempt body if it would replace any encrypted agent task."""
        if self.used_provider_bound_degradation:
            return False
        # A serialized encrypted agent task always names its ciphertext field literally.
        if b"encrypted_content" not in self.attempt_body and b"\\u" not in self.attempt_body:
            return False
        projection = replay_projection.sanitize_responses_body(
            self.attempt_body, degrade_encrypted_agents=True
        )
        if projection.body is None or projection.metrics.omission_markers == 0:
            return False
        self._provider_bound_body = (projection.body, projection.metrics.omission_markers)
        return True

    def apply_provider_bound_degradation(self, log: Log) -> bool:
        """Make the prepared degraded body the exchange's one degraded attempt."""
        if self._provider_bound_body is None:
            return False
        body, markers = self._provider_bound_body
        self._provider_bound_body = None
        self.used_provider_bound_degradation = True
        previous_bytes = len(self.attempt_body)
        self.attempt_body = body
        telemetry.record_counter("provider_bound_content_recovery_attempts")
        log(
            "provider_bound_content_recovery",
            f"omission_markers={markers} bytes={previous_bytes}->{len(body)} ",
        )
        return True

    def provider_bound_accepted(self, log: Log) -> None:
        """Record the degraded attempt accepted upstream, once its response completed."""
        if not self.used_provider_bound_degradation:
            return
        telemetry.record_counter("provider_bound_content_recovery_accepted")
        log("provider_bound_content_recovery_accepted", "")

    def recover_input_variant(self, log: Log) -> bool:
        """Project a smaller dialogue for an exact input validation refusal."""
        diagnostic = input_recovery.diagnose(self.attempt_body)
        log(
            "input_variant_validation_error",
            f"{input_recovery.format_diagnostic(diagnostic)} ",
        )
        recovery, metrics = input_recovery.build_recovery(
            self.attempt_body,
            RESPONSE_FAILED_COMPACTION_BUDGET,
            input_dependencies=self.input_dependencies,
            prompt_cache_key_removed=self.prompt_cache_key_removed,
        )
        if recovery is None or metrics is None:
            return False
        telemetry.record_counter("input_variant_dialogue_recovery_attempts")
        self.used_input_variant_dialogue = True
        self.input_variant_metrics = metrics
        previous_bytes = len(self.attempt_body)
        self.attempt_body = recovery
        log(
            "input_variant_dialogue_recovery",
            f"bytes={previous_bytes}->{metrics.recovery_bytes} "
            f"retained_messages={metrics.retained_messages} "
            f"dropped_input_items={metrics.dropped_input_items} "
            f"cache_key_removed={metrics.prompt_cache_key_removed} ",
        )
        return True

    def recover_response_failed(self, status_code: int, disposition: str, log: Log) -> bool:
        """Compact or trim the dialogue after a pre-content response.failed."""
        if not (status_code == HTTPStatus.BAD_REQUEST and disposition == "full"):
            return False
        if self.response_failed_stages < RESPONSE_FAILED_MAX_STAGES:
            compact, metrics = execution_recovery.compact_request(
                self.attempt_body,
                RESPONSE_FAILED_COMPACTION_BUDGET,
                input_dependencies=self.input_dependencies,
                prompt_cache_key_removed=self.prompt_cache_key_removed,
            )
            if compact is not None and metrics is not None:
                telemetry.record_counter("response_failed_compaction_attempts")
                self.response_failed_stages += 1
                metrics["stage"] = self.response_failed_stages
                self.compact_metrics = metrics
                self.used_response_failed_compaction = True
                previous_bytes = len(self.attempt_body)
                self.attempt_body = compact
                log(
                    "response_failed_compact_recovery",
                    f"stage={self.response_failed_stages}/{RESPONSE_FAILED_MAX_STAGES} "
                    f"bytes={previous_bytes}->{metrics['compact_bytes']} "
                    f"budget={metrics['budget_bytes']} "
                    f"removed_inputs={metrics['removed_inputs']} "
                    f"retained_inputs={metrics['retained_inputs']} "
                    f"cache_key_removed={metrics['prompt_cache_key_removed']} "
                    f"budget_met={metrics.get('budget_met', True)} ",
                )
                return True
        if self.used_response_failed_dialogue:
            return False
        recovery, metrics = execution_recovery.recover_dialogue(
            self.attempt_body,
            RESPONSE_FAILED_COMPACTION_BUDGET,
            input_dependencies=self.input_dependencies,
            prompt_cache_key_removed=self.prompt_cache_key_removed,
        )
        if recovery is None or metrics is None:
            return False
        telemetry.record_counter("response_failed_dialogue_recovery_attempts")
        self.used_response_failed_dialogue = True
        self.dialogue_metrics = metrics
        previous_bytes = len(self.attempt_body)
        self.attempt_body = recovery
        log(
            "response_failed_dialogue_recovery",
            f"bytes={previous_bytes}->{metrics['recovery_bytes']} "
            f"retained_messages={metrics['retained_messages']} "
            f"dropped_input_items={metrics['dropped_input_items']} "
            f"cache_key_removed={metrics['prompt_cache_key_removed']} ",
        )
        return True

    def recover_capacity(self, log: Log) -> bool:
        """Admit one smaller historical projection without altering active media."""
        compact, metrics = execution_recovery.compact_request(
            self.attempt_body,
            RESPONSE_FAILED_COMPACTION_BUDGET,
            input_dependencies=self.input_dependencies,
            prompt_cache_key_removed=self.prompt_cache_key_removed,
        )
        if compact is None or metrics is None:
            log("input_capacity_recovery_declined", "reason=required_input_retained ")
            return False
        self.used_capacity_recovery = True
        self.attempt_body = compact
        telemetry.record_counter("input_capacity_recovery_attempts")
        log(
            "input_capacity_recovery",
            f"bytes={metrics['original_bytes']}->{metrics['compact_bytes']} "
            f"removed_inputs={metrics['removed_inputs']} "
            f"retained_inputs={metrics['retained_inputs']} ",
        )
        return True

    def recover_provider_bound_degradation(self, log: Log) -> bool:
        """Make one attempt with encrypted agent task bodies replaced by the omission marker."""
        return self.prepare_provider_bound_degradation() and self.apply_provider_bound_degradation(
            log
        )
