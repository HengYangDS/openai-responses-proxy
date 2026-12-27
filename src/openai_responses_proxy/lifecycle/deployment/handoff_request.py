"""Controller-side handoff request and the settlement of its outcome."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from openai_responses_proxy.lifecycle.deployment import handoff

if TYPE_CHECKING:
    from collections.abc import Callable

    from openai_responses_proxy.lifecycle import context as runtime_context
    from openai_responses_proxy.lifecycle.deployment.handoff import RuntimeReader
    from openai_responses_proxy.lifecycle.deployment.handoff import RuntimeSnapshot
    from openai_responses_proxy.lifecycle.supervision import process


@dataclass(frozen=True, slots=True)
class HandoffSettlement:
    """How one controller-side handoff request ended."""

    acknowledged: RuntimeSnapshot | None = None
    recovered_runtime: RuntimeSnapshot | None = None
    failure: BaseException | None = None
    unresolved: bool = False


def request_settled(
    ctx: runtime_context.RuntimeContext,
    expected: RuntimeSnapshot,
    *,
    source_listener: process.OwnedProcess,
    source_runtime: RuntimeSnapshot,
    runtime_reader: RuntimeReader,
    timeout_seconds: float,
    validate: Callable[[RuntimeSnapshot], RuntimeSnapshot] | None = None,
) -> HandoffSettlement:
    """Request one handoff and resolve a controller failure from runtime evidence.

    ``validate`` turns the acknowledged result into the caller's value and its
    failure resolves like a request failure. A finalized successor found after a
    controller failure is returned as ``recovered_runtime``; an outcome the
    resolver cannot tell is ``unresolved``; any other failure is returned as
    ``failure`` for the caller to raise.
    """
    lease_seconds = handoff.predecessor_lease_seconds(ctx, timeout_seconds)
    try:
        result = handoff.request(
            ctx,
            dict(expected),
            runtime_reader=runtime_reader,
            timeout_seconds=timeout_seconds,
            lease_seconds=lease_seconds,
            source_listener=source_listener,
            source_runtime=source_runtime,
        )
        if validate is not None:
            result = validate(result)
    except BaseException as error:  # noqa: BLE001 handoff-outcome
        try:
            resolution, runtime = handoff.resolve_after_controller_failure(
                ctx,
                source_runtime,
                dict(expected),
                failure=error,
                runtime_reader=runtime_reader,
                timeout_seconds=timeout_seconds,
                lease_seconds=lease_seconds,
                source_listener=source_listener,
            )
        except OSError, RuntimeError:
            resolution, runtime = "unknown", None
        if resolution == "finalized" and runtime is not None:
            return HandoffSettlement(recovered_runtime=runtime, failure=error)
        if resolution == "unknown":
            return HandoffSettlement(failure=error, unresolved=True)
        return HandoffSettlement(failure=error)
    return HandoffSettlement(acknowledged=result)
