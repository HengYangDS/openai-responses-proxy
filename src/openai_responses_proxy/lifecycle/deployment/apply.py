"""Apply one admitted release to a fresh or current native runtime."""

from __future__ import annotations

import time
from contextlib import contextmanager
from typing import TYPE_CHECKING
from typing import Protocol

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import context as runtime_context
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import rollback as payload_rollback
from openai_responses_proxy.lifecycle import runtime_spec
from openai_responses_proxy.lifecycle.deployment import handoff
from openai_responses_proxy.lifecycle.deployment import strategy
from openai_responses_proxy.lifecycle.supervision import process
from openai_responses_proxy.lifecycle.transaction import execution as transaction
from openai_responses_proxy.serving import identity
from openai_responses_proxy.serving import roles as serving_roles

if TYPE_CHECKING:
    from collections.abc import Generator
    from collections.abc import Mapping
    from collections.abc import Sequence


class ServiceAdapter(Protocol):
    """Native supervision operations required by payload deployment."""

    def install(self, ctx: runtime_context.RuntimeContext) -> None:
        """Install service; NativeServiceUnavailableError guarantees no service mutation."""
        ...

    def uninstall(
        self, ctx: runtime_context.InstallationContext, executables: Sequence[str]
    ) -> None:
        """Remove the control root's native service and the watchdogs of these executables."""
        ...

    def terminate_runtime(
        self,
        ctx: runtime_context.RuntimeContext,
        *,
        timeout_seconds: float,
    ) -> int:
        """Terminate and prove exit of this generation's native runtime processes."""
        ...

    def configured_executable(self, ctx: runtime_context.InstallationContext) -> str | None:
        """Return the executable configured in the native service definition."""
        ...

    def status(self, ctx: runtime_context.InstallationContext) -> str:
        """Return the native service state for this installation."""
        ...


class UnknownDeploymentOutcome(errors.InstallError):
    """The deployment controller cannot prove whether the successor committed."""


@contextmanager
def closing_prepared(payload: transaction.PayloadTransaction, operation: str) -> Generator[None]:
    """Close a transaction that its transition refuses before any projection.

    A cleanup that fails is reported together with the refusal, under the refusal's type.
    """
    try:
        yield
    except BaseException as failure:
        try:
            payload.rollback_if_prepared()
        except BaseException as cleanup_error:
            message = (
                f"{operation} failed: {errors.failure_summary(failure)}; "
                f"prepared payload cleanup failed: {errors.failure_summary(cleanup_error)}"
            )
            raise _combined_failure(failure, message) from cleanup_error
        raise


def _combined_failure(failure: BaseException, message: str) -> errors.InstallError:
    """Report a secondary failure under the original error's class and next action."""
    combined = (
        type(failure)(message)
        if isinstance(failure, errors.InstallError)
        else errors.InstallError(message)
    )
    if isinstance(failure, errors.ProductError):
        combined.code = failure.code
        combined.next_command = failure.next_command
    return combined


def install(
    ctx: runtime_context.InstallationContext,
    payload: transaction.PayloadTransaction,
    *,
    adapter: ServiceAdapter,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float = 30.0,
) -> dict[str, object]:
    """Install fresh bytes or hand off one verified current native runtime.

    A runtime that answers where no generation is selected is no listener of this
    installation, and is refused as one whose process is not this installation's.
    """
    current = runtime_reader(ctx)
    if current is None and not process.listener_pids(ctx.port):
        return _fresh_install(
            payload,
            adapter=adapter,
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
        )
    if current is None:
        raise errors.InstallError("installed runtime identity is not verified")
    pid = current.get("pid")
    if type(pid) is not int:
        raise errors.InstallError("installed runtime identity is not verified")
    if not strategy.runtime_supports_handoff(current):
        raise errors.InstallError(
            "installed runtime is incompatible; remove it before installing this release"
        )
    source = generation.selected_context(ctx)
    if source is None:
        raise errors.InstallError("installed listener process generation is not verified")
    source_listener = handoff.capture_source_listener(source, current)
    control = generation.require_control_context(ctx)
    configured = adapter.configured_executable(control)
    if configured is None or runtime_spec.normalized_path(
        configured
    ) != runtime_spec.normalized_path(control.executable):
        raise errors.InstallError(
            "native supervisor is not bound to the lifecycle control executable"
        )
    return _upgrade(
        ctx,
        payload,
        adapter=adapter,
        current=current,
        source_listener=source_listener,
        runtime_reader=runtime_reader,
        timeout_seconds=timeout_seconds,
    )


def rollback(
    ctx: runtime_context.InstallationContext,
    retained: payload_rollback.RetainedRollback,
    *,
    adapter: ServiceAdapter,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float = 30.0,
) -> dict[str, object]:
    """Apply one retained predecessor through the ordinary upgrade machinery."""
    try:
        _capture_running_successor(ctx, runtime_reader(ctx))
    except errors.InstallError as error:
        raise errors.InstallError(
            f"rollback requires a verified running successor: {error}"
        ) from None
    payload = transaction.begin_rollback_transaction(ctx, retained)
    with closing_prepared(payload, "rollback"):
        result = install(
            ctx,
            payload,
            adapter=adapter,
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
        )
    if result.get("state") != "upgraded":
        raise errors.InstallError("rollback requires a verified running successor")
    return {
        "state": "rolled_back",
        "from_release": retained.successor.release,
        "to_release": retained.predecessor.release,
        "runtime": result["runtime"],
    }


def _capture_running_successor(
    ctx: runtime_context.InstallationContext, runtime: handoff.RuntimeSnapshot | None
) -> None:
    """Prove a handoff-capable successor and its captured listener before rollback."""
    if runtime is None or not strategy.runtime_supports_handoff(runtime):
        raise errors.InstallError("runtime is not a handoff-capable successor")
    source = generation.selected_context(ctx)
    if source is None:
        raise errors.InstallError("no generation is selected")
    handoff.capture_source_listener(source, runtime)


def _fresh_install(
    payload: transaction.PayloadTransaction,
    *,
    adapter: ServiceAdapter,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float,
) -> dict[str, object]:
    payload.commit_projection()
    candidate = payload.context
    try:
        payload.activate()
        adapter.install(candidate)
        runtime = wait_for_serving_runtime(
            candidate,
            payload.expected,
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
        )
    except BaseException as install_error:
        service_unavailable = isinstance(install_error, errors.NativeServiceUnavailableError)
        if not service_unavailable:
            try:
                discard_runtime(
                    candidate,
                    adapter=adapter,
                    timeout_seconds=timeout_seconds,
                )
            except UnknownDeploymentOutcome as cleanup_error:
                cleanup_cause = cleanup_error.__cause__ or cleanup_error
                detail = (
                    f"fresh installation failed: {errors.failure_summary(install_error)}; "
                    "candidate runtime cleanup is unconfirmed; "
                    f"cleanup failure: {errors.failure_summary(cleanup_cause)}"
                )
                unknown = UnknownDeploymentOutcome(f"{detail}; transaction preserved for recovery")
                try:
                    payload.preserve_for_recovery(str(unknown))
                except BaseException as recovery_error:
                    raise UnknownDeploymentOutcome(
                        f"{detail}; recovery record failed: "
                        f"{errors.failure_summary(recovery_error)}"
                    ) from recovery_error
                raise unknown from cleanup_error
        try:
            payload.rollback()
        except BaseException as rollback_error:
            failure = (
                errors.NativeServiceUnavailableError if service_unavailable else errors.InstallError
            )
            raise failure(
                f"fresh installation failed: {errors.failure_summary(install_error)}; "
                f"payload rollback failed: {errors.failure_summary(rollback_error)}"
            ) from rollback_error
        raise
    payload.finalize(runtime)
    return {"state": "installed", "runtime": runtime}


def _upgrade(
    ctx: runtime_context.InstallationContext,
    payload: transaction.PayloadTransaction,
    *,
    adapter: ServiceAdapter,
    current: dict[str, object],
    source_listener: process.OwnedProcess,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float,
) -> dict[str, object]:
    payload.commit_projection()
    candidate = payload.context
    handoff_attempted = False
    successor_committed = False
    try:
        payload.activate()
        handoff_attempted = True
        runtime = request_handoff(
            candidate,
            payload.expected,
            current=current,
            source_listener=source_listener,
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
        )
        successor_committed = True
        bind_control_supervisor(adapter, generation.require_control_context(ctx))
    except UnknownDeploymentOutcome as exc:
        try:
            payload.preserve_for_recovery(str(exc))
        except BaseException as preserve_error:
            raise UnknownDeploymentOutcome(
                f"{exc}; preserving the recovery record also failed: "
                f"{errors.failure_summary(preserve_error)}"
            ) from preserve_error
        raise
    except BaseException as upgrade_error:
        if successor_committed:
            try:
                payload.preserve_for_recovery(
                    "successor committed but native supervisor rebind failed; "
                    f"failure: {errors.failure_summary(upgrade_error)}"
                )
            except BaseException as preserve_error:
                unknown = UnknownDeploymentOutcome(
                    "successor committed but native supervisor recovery is unconfirmed; "
                    f"rebind failure: {errors.failure_summary(upgrade_error)}; "
                    f"preserve failure: {errors.failure_summary(preserve_error)}"
                )
                raise unknown from preserve_error
            raise UnknownDeploymentOutcome(
                "successor committed but native supervisor rebind failed; "
                "transaction preserved for recovery"
            ) from upgrade_error
        if handoff_attempted:
            try:
                _require_serving_predecessor(
                    ctx,
                    failure=upgrade_error,
                    source_listener=source_listener,
                    source_runtime=current,
                    runtime_reader=runtime_reader,
                )
            except BaseException as proof_error:
                unknown = UnknownDeploymentOutcome(
                    "failed handoff cannot prove that the predecessor still serves; "
                    f"handoff failure: {errors.failure_summary(upgrade_error)}; "
                    f"proof failure: {errors.failure_summary(proof_error)}"
                )
                try:
                    payload.preserve_for_recovery(str(unknown))
                except BaseException as preserve_error:
                    raise UnknownDeploymentOutcome(
                        f"{unknown}; preserving the recovery record also failed: "
                        f"{errors.failure_summary(preserve_error)}"
                    ) from preserve_error
                raise unknown from proof_error
        try:
            payload.rollback()
        except BaseException as rollback_error:
            raise _combined_failure(
                upgrade_error,
                f"upgrade failed: {errors.failure_summary(upgrade_error)}; "
                f"rollback also failed: {errors.failure_summary(rollback_error)}",
            ) from rollback_error
        raise
    payload.finalize(runtime)
    return {"state": "upgraded", "runtime": runtime}


def bind_control_supervisor(
    adapter: ServiceAdapter,
    control: runtime_context.RuntimeContext,
) -> None:
    """Bind durable supervision to the newest lifecycle-capable generation."""
    adapter.install(control)
    configured = adapter.configured_executable(control)
    if configured is None or runtime_spec.normalized_path(
        configured
    ) != runtime_spec.normalized_path(control.executable):
        raise errors.InstallError("native supervisor did not bind the lifecycle control executable")


def _require_serving_predecessor(
    ctx: runtime_context.InstallationContext,
    *,
    failure: BaseException,
    source_listener: process.OwnedProcess,
    source_runtime: dict[str, object],
    runtime_reader: handoff.RuntimeReader,
) -> None:
    """Raise unless runtime evidence proves that the captured predecessor still serves.

    ``failure`` is what ended the handoff request.
    """
    if not handoff.predecessor_serves(
        ctx,
        failure=failure,
        source_listener=source_listener,
        source_runtime=source_runtime,
        runtime_reader=runtime_reader,
    ):
        raise errors.InstallError(
            "predecessor listener does not answer as captured, accepting and with no handoff begun"
        )


def _remove_candidate_supervision(
    candidate: runtime_context.RuntimeContext, *, adapter: ServiceAdapter
) -> None:
    """Uninstall only the candidate's own supervisor and prove its supervision absent."""
    configured = adapter.configured_executable(candidate)
    if configured is None:
        if adapter.status(candidate) != "absent":
            raise errors.InstallError("candidate native supervisor identity is unproved")
    else:
        if runtime_spec.normalized_path(configured) != runtime_spec.normalized_path(
            candidate.executable
        ):
            raise errors.InstallError("candidate native supervisor identity is unproved")
        adapter.uninstall(candidate, [candidate.executable])
    if adapter.status(candidate) != "absent":
        raise errors.InstallError("candidate native supervision is not absent")


def discard_runtime(
    candidate: runtime_context.RuntimeContext,
    *,
    adapter: ServiceAdapter,
    timeout_seconds: float,
) -> None:
    """Remove candidate supervision and processes before payload rollback."""
    try:
        _remove_candidate_supervision(candidate, adapter=adapter)
        adapter.terminate_runtime(candidate, timeout_seconds=timeout_seconds)
    except BaseException as cleanup_error:
        raise UnknownDeploymentOutcome(
            "candidate runtime cleanup is unconfirmed; transaction preserved for recovery"
        ) from cleanup_error


def _successor_runtime(result: Mapping[str, object]) -> dict[str, object]:
    """Return the successor runtime that a completed handoff reports."""
    runtime = result.get("runtime")
    if not isinstance(runtime, dict) or not all(isinstance(key, str) for key in runtime):
        raise errors.InstallError("handoff did not return successor runtime proof")
    return {key: value for key, value in runtime.items() if isinstance(key, str)}


def request_handoff(
    ctx: runtime_context.RuntimeContext,
    expected: Mapping[str, object],
    *,
    current: dict[str, object],
    source_listener: process.OwnedProcess,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float,
) -> dict[str, object]:
    """Request handoff and resolve controller failure from runtime evidence."""
    lease_seconds = handoff.predecessor_lease_seconds(ctx, timeout_seconds)
    try:
        result = handoff.request(
            ctx,
            dict(expected),
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
            lease_seconds=lease_seconds,
            source_listener=source_listener,
            source_runtime=current,
        )
        return _successor_runtime(result)
    except BaseException as error:
        try:
            resolution, runtime = handoff.resolve_after_controller_failure(
                ctx,
                current,
                dict(expected),
                failure=error,
                runtime_reader=runtime_reader,
                timeout_seconds=timeout_seconds,
                lease_seconds=lease_seconds,
                source_listener=source_listener,
            )
        except OSError, errors.InstallError:
            resolution, runtime = "unknown", None
        if resolution == "finalized" and runtime is not None:
            return runtime
        if resolution == "unknown":
            raise UnknownDeploymentOutcome(
                "handoff outcome is unconfirmed; transaction preserved for recovery"
            ) from error
        raise


def wait_for_serving_runtime(
    ctx: runtime_context.RuntimeContext,
    expected: Mapping[str, object],
    *,
    runtime_reader: handoff.RuntimeReader,
    timeout_seconds: float,
) -> dict[str, object]:
    """Wait for one accepting listener with the exact release identity."""
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        runtime = runtime_reader(ctx)
        if isinstance(runtime, dict):
            pid = runtime.get("pid")
            runtime_process = (
                process.capture_executable(
                    pid,
                    ctx.executable,
                    roles=serving_roles.LISTENER_ROLES,
                )
                if type(pid) is int and pid > 0
                else None
            )
            if (
                type(pid) is int
                and pid > 0
                and process.verified_proxy_listener_pids(ctx) == [pid]
                and runtime_process is not None
                and _runtime_matches(runtime, expected)
            ):
                return runtime
        time.sleep(0.1)
    raise errors.InstallError("released successor did not prove SERVING identity")


def _runtime_matches(runtime: Mapping[str, object], expected: Mapping[str, object]) -> bool:
    return (
        identity.runtime_payload_matches(runtime, expected)
        and runtime.get("accepting") is True
        and runtime.get("draining") is not True
    )
