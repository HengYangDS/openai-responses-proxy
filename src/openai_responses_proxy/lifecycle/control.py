"""Read status or reload the installed OpenAI Responses Proxy payload."""

from __future__ import annotations

import http.client
import json
import time
import urllib.error
import urllib.request
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING

from openai_responses_proxy import errors
from openai_responses_proxy import product_identity
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import context as runtime_context
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import projection
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle import rollback as payload_rollback
from openai_responses_proxy.lifecycle import runtime_spec
from openai_responses_proxy.lifecycle import uninstall
from openai_responses_proxy.lifecycle.deployment import apply
from openai_responses_proxy.lifecycle.deployment import handoff
from openai_responses_proxy.lifecycle.deployment import strategy
from openai_responses_proxy.lifecycle.supervision import process
from openai_responses_proxy.lifecycle.supervision.native_service import adapter
from openai_responses_proxy.lifecycle.transaction import recovery as transaction
from openai_responses_proxy.runtime import config as runtime_config
from openai_responses_proxy.runtime import loopback
from openai_responses_proxy.serving import identity
from openai_responses_proxy.serving import roles as serving_roles

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping


def read_runtime(ctx: runtime_context.InstallationContext) -> dict[str, object] | None:
    """Read the proxy's secret-free health snapshot from loopback only."""
    request = urllib.request.Request(
        runtime_config.loopback_url(ctx.port, "/healthz"),
        headers={"Accept": "application/json"},
        method="GET",
    )
    try:
        with loopback.open_request(request, timeout_seconds=2) as response:
            if response.status != HTTPStatus.OK:
                return None
            payload: object = json.loads(response.read())
    except (
        OSError,
        urllib.error.URLError,
        http.client.HTTPException,
        json.JSONDecodeError,
        ValueError,
    ):
        return None
    if not isinstance(payload, dict) or not all(isinstance(key, str) for key in payload):
        return None
    return {key: value for key, value in payload.items() if isinstance(key, str)}


def status(
    ctx: runtime_context.InstallationContext,
    *,
    include_rollback: bool = True,
) -> dict[str, object]:
    """Return non-secret runtime and transaction evidence without mutation.

    Without a selected generation no payload location is read: no payload is verified, no
    listener or runtime is this installation's, and whatever is at the command path is foreign.
    """
    selector_error: str | None = None
    try:
        active = generation.selected_context(ctx)
    except errors.InstallError as exc:
        active = None
        selector_error = str(exc)
    installed_error: str | None = None
    try:
        installed = records.read_installed(ctx)
    except errors.InstallError as exc:
        installed = None
        installed_error = str(exc)
    integrity_ok, integrity_detail = _payload_integrity(active)
    try:
        control_ctx = generation.control_context(ctx)
    except errors.InstallError:
        control_ctx = active
    service, supervision_bound = _observe_supervision(ctx, control_ctx)
    listeners = process.verified_proxy_listener_pids(active) if active is not None else []
    runtime = read_runtime(ctx)
    pid = runtime.get("pid") if isinstance(runtime, dict) else None
    runtime_process = (
        process.capture_executable(
            pid,
            active.executable,
            roles=serving_roles.LISTENER_ROLES,
        )
        if active is not None and type(pid) is int
        else None
    )
    committed = (
        identity.committed_payload(Path(active.executable))
        if active is not None and integrity_ok
        else None
    )
    installed_matches_payload = installed_names(ctx, installed, committed)
    runtime_matches_payload = (
        isinstance(runtime, dict)
        and committed is not None
        and identity.runtime_payload_matches(runtime, committed.handoff())
        and runtime.get("accepting") is True
        and runtime.get("draining") is False
    )
    if (
        type(pid) is not int
        or (listeners != [pid] and runtime_process is None)
        or not runtime_matches_payload
    ):
        runtime = None
    installed_command = (
        Path(records.require_command(installed)) if installed is not None else Path(ctx.command)
    )
    command_state = (
        command.status(installed_command, Path(control_ctx.executable))
        if control_ctx is not None
        else command.status_without_payload(installed_command)
    )
    payload_transaction = records.status(ctx)
    rollback_status = (
        (
            payload_rollback.RetainedRollbackStatus(
                state="deferred",
                detail="payload transaction owns rollback finalization",
            )
            if payload_transaction is not None
            else payload_rollback.status(ctx)
        )
        if include_rollback
        else None
    )
    install_root = Path(ctx.install_dir)
    absent = (
        installed is None
        and not install_root.exists()
        and not install_root.is_symlink()
        and service == "absent"
        and not listeners
        and runtime is None
        and payload_transaction is None
        and command_state.get("state") == "absent"
    )
    installation_ready = (
        integrity_ok
        and installed_matches_payload
        and command_state.get("state") == "owned"
        and payload_transaction is None
    )
    if selector_error is not None:
        lifecycle_state, detail = "invalid", selector_error
    elif installed_error is not None:
        lifecycle_state, detail = "invalid", installed_error
    elif isinstance(payload_transaction, dict) and payload_transaction.get("state") == "invalid":
        lifecycle_state, detail = "invalid", str(payload_transaction["detail"])
    elif rollback_status is not None and rollback_status.state == "invalid":
        lifecycle_state, detail = (
            "invalid",
            rollback_status.detail or "selected rollback predecessor is invalid",
        )
    elif absent:
        integrity_detail = "not installed"
        lifecycle_state, detail = "not_installed", "not installed"
    elif installation_ready and service == "running" and supervision_bound and runtime is not None:
        lifecycle_state, detail = "running", "healthy"
    elif (
        installation_ready
        and service == "installed"
        and runtime is None
        and not listeners
        and active is not None
        and _stopped_supervisor_is_bound(active)
    ):
        lifecycle_state, detail = "stopped", "native supervisor is stopped"
    elif (
        isinstance(payload_transaction, dict)
        and payload_transaction.get("state")
        in {
            "prepared",
            "materialized",
            "activated",
            "recovery_required",
        }
        | records.TERMINAL_STATES
    ):
        lifecycle_state, detail = (
            "recovery_required",
            (
                "payload cleanup is required"
                if payload_transaction["state"] in records.TERMINAL_STATES
                else "payload recovery is required"
            ),
        )
    else:
        lifecycle_state = "degraded"
        if not integrity_ok:
            detail = integrity_detail
        elif installed is not None and not installed_matches_payload:
            detail = "installed release state does not match selected payload"
        elif service != "running":
            detail = f"native service is {service}"
        elif not supervision_bound:
            detail = "native supervisor is not bound to the lifecycle control executable"
        elif runtime is None:
            detail = "listener runtime identity is unavailable"
        elif command_state.get("state") != "owned":
            detail = "native command ownership is unavailable"
        else:
            detail = "installation is degraded"
    evidence: dict[str, object] = {
        "state": lifecycle_state,
        "detail": detail,
        "release": records.require_version(installed) if installed is not None else None,
        "command": command_state,
        "payload_integrity": {"ok": integrity_ok, "detail": integrity_detail},
        "service": service,
        "listener_pids": listeners,
        "runtime": runtime,
        "payload_transaction": payload_transaction,
    }
    if rollback_status is not None:
        evidence["rollback"] = {
            key: value
            for key, value in {
                "state": rollback_status.state,
                "from_release": rollback_status.from_release,
                "to_release": rollback_status.to_release,
                "detail": rollback_status.detail,
            }.items()
            if value is not None
        }
    return evidence


def _payload_integrity(active: runtime_context.RuntimeContext | None) -> tuple[bool, str]:
    """Verify the selected generation's manifest; without a selection there is none to read."""
    if active is None:
        return False, generation.NO_SELECTION
    try:
        return projection.verify_payload_manifest(active)
    except errors.InstallError as exc:
        return False, str(exc)


def installed_names(
    ctx: runtime_context.InstallationContext,
    installed: Mapping[str, object] | None,
    committed: identity.LoadedPayloadIdentity | None,
) -> bool:
    """Return whether the installed record names this committed payload as the active selection."""
    if installed is None or committed is None:
        return False
    try:
        selection = generation.read(ctx)
    except errors.InstallError:
        return False
    return (
        selection is not None
        and installed.get("version") == committed.release
        and installed.get("receipt_sha256") == committed.release_receipt_sha256
        and installed.get("command") == ctx.command
        and installed.get("transaction_id") == selection.active
    )


def _observe_supervision(
    ctx: runtime_context.InstallationContext, control_ctx: runtime_context.RuntimeContext | None
) -> tuple[str, bool]:
    """Classify native supervision and prove a running one binds the current control projection.

    Without a control generation a running supervisor binds no executable of this installation.
    """
    try:
        native = adapter()
        service = native.status(ctx)
        if service != "running":
            return service, False
        configured = native.configured_executable(ctx)
        bound = (
            control_ctx is not None
            and configured is not None
            and runtime_spec.normalized_path(configured)
            == runtime_spec.normalized_path(control_ctx.executable)
        )
        if control_ctx is not None and bound and not native.projection_is_current(control_ctx):
            return "outdated", True
    except OSError, errors.InstallError, errors.UnsupportedPlatformError:
        return "unknown", False
    else:
        return service, bound


def _stopped_supervisor_is_bound(active: runtime_context.RuntimeContext) -> bool:
    """Prove a stopped supervisor declares the control executable for a free installed port."""
    try:
        installed_port = runtime_spec.environment(runtime_spec.path(active))[
            runtime_config.PROXY_PORT_ENV
        ]
        control_ctx = generation.require_control_context(active)
        configured = adapter().configured_executable(control_ctx)
    except OSError, errors.InstallError, errors.UnsupportedPlatformError:
        return False
    return (
        installed_port == str(active.port)
        and not process.listener_pids(active.port)
        and configured is not None
        and runtime_spec.normalized_path(configured)
        == runtime_spec.normalized_path(control_ctx.executable)
    )


def start_supervised(
    ctx: runtime_context.RuntimeContext, *, timeout_seconds: float
) -> dict[str, object]:
    """Bind native supervision for one verified installation and prove its SERVING listener."""
    committed = identity.committed_payload(Path(ctx.executable))
    if committed is None:
        raise errors.InstallError("installed payload changed before supervised start")
    apply.bind_control_supervisor(adapter(), generation.require_control_context(ctx))
    try:
        return apply.wait_for_serving_runtime(
            ctx,
            committed.handoff(),
            runtime_reader=read_runtime,
            timeout_seconds=timeout_seconds,
        )
    except errors.InstallError as exc:
        raise errors.InstallError(
            "native supervisor started but no listener proved SERVING identity "
            f"within {timeout_seconds:g}s"
        ) from exc


def reload(
    ctx: runtime_context.InstallationContext, timeout_seconds: float = 30.0
) -> dict[str, object]:
    """Hand off the installed payload and rebind its supervisor, or start it when stopped.

    Without a selected generation there is nothing to start and nothing to hand off.
    """
    installed = records.read_installed(ctx)
    install_root = Path(ctx.install_dir)
    if installed is None and not install_root.exists() and not install_root.is_symlink():
        raise errors.NotInstalledError
    transaction_state = records.status(ctx)
    if transaction_state is not None:
        if transaction_state.get("state") == "invalid":
            raise errors.RecoveryStateError(
                "payload transaction evidence is invalid; preserve it for diagnosis"
            )
        raise errors.RecoveryRequiredError("complete payload recovery before reloading")
    selected = generation.selected_context(ctx)
    runtime = read_runtime(ctx)
    if runtime is None or not strategy.runtime_supports_handoff(runtime):
        if (
            runtime is None
            and status(ctx, include_rollback=False)["state"] == "stopped"
            and selected is not None
        ):
            started = start_supervised(selected, timeout_seconds=timeout_seconds)
            return {"state": "started", "new_pid": started["pid"]}
        raise errors.InstallError("installed runtime is not healthy enough to reload")
    integrity_ok, integrity_detail = (
        projection.verify_payload_manifest(selected)
        if selected is not None
        else (False, generation.NO_SELECTION)
    )
    if selected is None or not integrity_ok:
        raise errors.InstallError(
            f"payload integrity check failed before handoff reload: {integrity_detail}"
        )
    native = adapter()
    control_ctx = generation.require_control_context(ctx)
    configured = native.configured_executable(control_ctx)
    if configured is None or runtime_spec.normalized_path(
        configured
    ) != runtime_spec.normalized_path(control_ctx.executable):
        raise errors.InstallError(
            "native supervisor is not bound to the lifecycle control executable",
            next_command=product_identity.command("status", "--json"),
        )
    expected = handoff.expected_metadata(selected.payload_dir)
    lease_seconds = handoff.predecessor_lease_seconds(ctx, timeout_seconds)
    source_listener = handoff.capture_source_listener(selected, runtime)
    reloaded: dict[str, object]
    try:
        result = handoff.request(
            selected,
            expected,
            runtime_reader=read_runtime,
            timeout_seconds=timeout_seconds,
            lease_seconds=lease_seconds,
            source_listener=source_listener,
            source_runtime=runtime,
        )
    except BaseException as handoff_exc:
        try:
            resolution, resolved_runtime = handoff.resolve_after_controller_failure(
                selected,
                runtime,
                expected,
                failure=handoff_exc,
                runtime_reader=read_runtime,
                timeout_seconds=timeout_seconds,
                lease_seconds=lease_seconds,
                source_listener=source_listener,
            )
        except OSError, RuntimeError:
            resolution, resolved_runtime = "unknown", None
        if resolution == "finalized" and isinstance(resolved_runtime, dict):
            reloaded = {
                "state": "reloaded",
                "old_pid": runtime["pid"],
                "new_pid": resolved_runtime["pid"],
                "transaction_id": expected["transaction_id"],
                "recovered_after_controller_failure": True,
            }
        elif resolution == "unknown":
            raise errors.InstallError(
                "reload handoff outcome is unconfirmed; inspect transaction-bound listener health"
            ) from handoff_exc
        else:
            raise
    else:
        reloaded = {
            "state": "reloaded",
            "old_pid": result["old_pid"],
            "new_pid": result["child_pid"],
        }
    try:
        apply.bind_control_supervisor(native, control_ctx)
    except Exception as bind_exc:
        raise errors.InstallError(
            f"listener {reloaded['new_pid']} serves after the handoff, but native supervisor "
            f"rebind failed: {errors.failure_summary(bind_exc)}"
        ) from bind_exc
    return reloaded


def recover(
    ctx: runtime_context.InstallationContext,
    *,
    announce_wait: Callable[[float], None] | None = None,
) -> dict[str, object]:
    """Converge one interrupted payload transaction and its native supervisor.

    A transaction that reached activation may have left a handoff request pending at a
    listener that shows itself at rest. Before such a transaction is restored, recovery waits
    until that listener can begin no request that it accepted before it answered the first
    health read, and decides on a read that is asked afterwards. ``announce_wait`` is told
    the length of that wait before it begins.
    """
    if (pending := records.status(ctx)) is not None and pending.get("state") == "purged":
        return uninstall.uninstall_product(ctx, purge=True)

    def bind_terminal(control: runtime_context.RuntimeContext) -> None:
        native = adapter()
        native.install(control)
        configured = native.configured_executable(control)
        if configured is None or runtime_spec.normalized_path(
            configured
        ) != runtime_spec.normalized_path(control.executable):
            raise errors.RecoveryStateError(
                "payload recovery cannot close before native supervisor identity is proved"
            )

    def discard_native(candidate: runtime_context.RuntimeContext) -> None:
        apply.discard_runtime(candidate, adapter=adapter(), timeout_seconds=5.0)

    runtime = read_runtime(ctx)
    # The read has returned: the listener answered it no later than this moment.
    answered = time.monotonic()

    def read_after_wait() -> dict[str, object] | None:
        if announce_wait is not None:
            announce_wait(handoff.LONGEST_WAIT_AT_REST_SECONDS)
        handoff.wait_out_any_request(answered)
        return read_runtime(ctx)

    return transaction.recover(
        ctx,
        runtime=runtime,
        read_after_wait=read_after_wait,
        bind_terminal=bind_terminal,
        discard_native=discard_native,
    )


def rollback(
    ctx: runtime_context.InstallationContext,
    *,
    to_release: str,
    timeout_seconds: float = 30.0,
) -> dict[str, object]:
    """Converge on one explicit installed or retained release."""
    try:
        records.version_key(to_release)
    except errors.InstallError as exc:
        raise errors.RollbackStateError("requested rollback release is invalid") from exc
    if records.status(ctx) is not None:
        raise errors.RecoveryRequiredError("complete payload recovery before rollback")
    try:
        installed = records.read_installed(ctx)
        active = generation.selected_context(ctx) if installed is not None else None
        active_identity = (
            identity.committed_payload(Path(active.executable)) if active is not None else None
        )
        selection = generation.read(ctx) if installed is not None else None
    except errors.InstallError as exc:
        raise errors.RollbackStateError(str(exc)) from exc
    if installed is not None and records.require_version(installed) == to_release:
        observed = status(ctx, include_rollback=False)
        if not (
            observed.get("state") == "running"
            and observed.get("release") == to_release
            and active_identity is not None
            and active_identity.release == to_release
            and installed.get("receipt_sha256") == active_identity.release_receipt_sha256
            and selection is not None
            and installed.get("transaction_id") == selection.active
        ):
            raise errors.RollbackStateError(
                "requested rollback release is installed but not proven active"
            )
        return {"state": "unchanged", "release": to_release}
    try:
        retained = payload_rollback.load_retained_or_none(ctx)
    except errors.InstallError as exc:
        raise errors.RollbackStateError(str(exc)) from exc
    if retained is None:
        return {"state": "unavailable", "detail": "no verified predecessor is retained"}
    if retained.predecessor.release != to_release:
        raise errors.RollbackStateError(
            f"requested release {to_release} is not the verified predecessor"
        )
    return apply.rollback(
        ctx,
        retained,
        adapter=adapter(),
        runtime_reader=read_runtime,
        timeout_seconds=timeout_seconds,
    )
