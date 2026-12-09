"""Reconcile an interrupted transaction with exact serving and journal evidence.

Recovery proves the terminal generation before delegating its durable effects
and disposal. It never reconstructs a live controller capability.
"""

from __future__ import annotations

from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import context as runtime_context
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.transaction import completion
from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import identity

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping


def recover(
    ctx: runtime_context.InstallationContext,
    *,
    runtime: Mapping[str, object] | None,
    read_after_wait: Callable[[], Mapping[str, object] | None],
    bind_terminal: Callable[[runtime_context.RuntimeContext], None],
    discard_native: Callable[[runtime_context.RuntimeContext], None],
) -> dict[str, object]:
    """Recover one transaction and bind its terminal runtime before closing it.

    ``runtime`` is health as the caller read it. ``read_after_wait`` waits until a listener
    can begin no handoff request that it accepted before it answered that read, and returns
    health as read afterwards. It is asked only where a transaction whose request may be
    pending would be restored.
    """
    if records.status(ctx) is None:
        records.remove_stale_journal_temporaries(ctx)
        return {"state": "not_required"}
    try:
        journal = records.read_journal(ctx)
    except errors.InstallError as exc:
        raise errors.RecoveryStateError(str(exc)) from exc
    if journal["state"] in records.TERMINAL_STATES:
        return completion.finish_cleanup(ctx, journal)
    phase = str(journal.get("phase") or journal["state"])
    if phase == "prepared":
        return _close_prepared(ctx, journal)
    return _reconcile(
        ctx,
        journal=journal,
        phase=phase,
        runtime=runtime,
        read_after_wait=read_after_wait,
        bind_terminal=bind_terminal,
        discard_native=discard_native,
    )


def _reconcile(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    phase: str,
    runtime: Mapping[str, object] | None,
    read_after_wait: Callable[[], Mapping[str, object] | None] | None,
    bind_terminal: Callable[[runtime_context.RuntimeContext], None],
    discard_native: Callable[[runtime_context.RuntimeContext], None],
) -> dict[str, object]:
    """Decide one mutated transaction on one health snapshot.

    Only a transaction that reached activation and is not fresh arrives at the last decision,
    the restoration of the prior generation. Its controller activated it before it sent the
    handoff request, so that request may be pending: a listener that has received a request
    and not begun it shows the same session at rest as one that never will. With
    ``read_after_wait`` nothing is restored on such a snapshot. The request is waited out,
    and the snapshot that is read afterwards is decided here again, by every rule above, and
    without another wait.
    """
    candidate = _recovery_candidate(ctx, journal)
    if phase == "materialized" and not _runtime_matches_projection(runtime, candidate):
        return _rollback_materialized(
            ctx,
            journal=journal,
            runtime=runtime,
            bind_terminal=bind_terminal,
            discard_native=discard_native,
        )
    installed = records.read_installed(ctx)
    if installed is not None and _installed_matches_transaction(
        installed,
        journal=journal,
        candidate=candidate,
        command_path=ctx.command,
    ):
        return completion.close_finalized(
            ctx,
            journal=journal,
            bind_terminal=bind_terminal,
        )
    if runtime is not None and _candidate_committed(runtime, candidate):
        if phase == "materialized":
            rollback = records.transaction_root(ctx) / "rollback"
            snapshot = command.read_snapshot(
                rollback, expected_sha256=str(journal["snapshot_sha256"])
            )
            generation.select(
                ctx,
                active=str(journal["transaction_id"]),
                predecessor=(
                    str(journal["previous_generation"])
                    if journal.get("previous_generation") is not None
                    and generation.path(ctx, str(journal["previous_generation"])).is_dir()
                    else None
                ),
            )
            command.project(
                Path(ctx.command),
                Path(generation.require_control_context(ctx).executable),
                previous=snapshot,
            )
        return completion.finalize_installation(
            ctx,
            journal=journal,
            runtime=runtime,
            bind_terminal=bind_terminal,
        )
    if journal["fresh"] is True:
        if runtime is not None:
            raise errors.InstallError(
                "payload recovery runtime does not match the candidate projection"
            )
        return _rollback_materialized(
            ctx,
            journal=journal,
            runtime=runtime,
            bind_terminal=bind_terminal,
            discard_native=discard_native,
        )
    previous = _prior_generation_at_rest(ctx, journal=journal, runtime=runtime)
    if read_after_wait is not None:
        # A restoration that would be refused is refused now, and not after the wait.
        completion.admit_prior_projection(ctx, journal, previous)
        return _reconcile(
            ctx,
            journal=journal,
            phase=phase,
            runtime=read_after_wait(),
            read_after_wait=None,
            bind_terminal=bind_terminal,
            discard_native=discard_native,
        )
    return _restore_prior_generation(
        ctx, journal=journal, previous=previous, bind_terminal=bind_terminal
    )


def _close_prepared(
    ctx: runtime_context.InstallationContext, journal: Mapping[str, object]
) -> dict[str, object]:
    """Close a transaction that never selected its candidate nor changed the command.

    Its writer may have stopped anywhere before it recorded ``materialized``. Only what that
    writer writes may remain beside the journal, and all of it is proved before any change:
    the transaction root and its ``rollback`` directory, the command snapshot whose digest
    the journal records, the candidate files whose digests it lists, and the temporary files
    that killed writes of those files left. Terminal cleanup then removes exactly these.
    """
    if generation.read(ctx) != completion.prior_selection(journal):
        raise errors.RecoveryStateError("prepared transaction selection changed")
    _require_owned_rollback(ctx, journal)
    candidate = not completion.reuses_retained_generation(journal) and _owned_candidate(
        ctx, journal
    )
    return completion.complete_transaction(
        ctx, journal, outcome="rolled_back" if candidate else "closed"
    )


def _require_owned_rollback(
    ctx: runtime_context.InstallationContext, journal: Mapping[str, object]
) -> None:
    """Prove that the transaction root holds at most its rollback directory and snapshot."""
    root = records.transaction_root(ctx)
    if not root.exists():
        return
    unowned = errors.RecoveryStateError("prepared transaction contains unowned content")
    if any(entry.name != "rollback" for entry in root.iterdir()):
        raise unowned
    rollback = root / "rollback"
    if not rollback.exists() and not rollback.is_symlink():
        return
    if rollback.is_symlink() or not rollback.is_dir():
        raise unowned
    for entry in rollback.iterdir():
        if owned_files.stale_temporary_target(entry) == command.SNAPSHOT_FILENAME:
            continue
        if entry.name != command.SNAPSHOT_FILENAME or journal.get("snapshot_sha256") is None:
            raise unowned
        try:
            snapshot = owned_files.regular_file(
                root, f"rollback/{command.SNAPSHOT_FILENAME}", "command snapshot"
            )
        except errors.InstallError as exc:
            raise unowned from exc
        if digest.sha256_file(snapshot) != journal["snapshot_sha256"]:
            raise unowned


def _owned_candidate(
    ctx: runtime_context.InstallationContext, journal: Mapping[str, object]
) -> bool:
    """Return whether the candidate generation exists, proving that only its listed files do."""
    candidate = generation.path(ctx, str(journal["transaction_id"]))
    if not candidate.exists() and not candidate.is_symlink():
        return False
    unowned = errors.RecoveryStateError("prepared transaction contains unowned content")
    if candidate.is_symlink() or not candidate.is_dir():
        raise unowned
    prefix = f"{generation.GENERATIONS_DIRNAME}/{journal['transaction_id']}/"
    listed = {
        name.removeprefix(prefix): expected
        for name, expected in records.removal_files(journal).items()
    }
    directories = {
        parent.as_posix()
        for relative in listed
        for parent in PurePosixPath(relative).parents
        if parent != PurePosixPath(".")
    }
    for path in candidate.rglob("*"):
        relative = path.relative_to(candidate).as_posix()
        if path.is_symlink():
            raise unowned
        if path.is_dir():
            if relative not in directories:
                raise unowned
            continue
        if (target := owned_files.stale_temporary_target(path)) is not None:
            if PurePosixPath(relative).with_name(target).as_posix() not in listed:
                raise unowned
            continue
        if relative not in listed or digest.sha256_file(path) != listed[relative]:
            raise unowned
    return True


def _recovery_candidate(
    ctx: runtime_context.InstallationContext,
    journal: Mapping[str, object],
) -> identity.LoadedPayloadIdentity:
    """Verify one mutated transaction and its exact candidate projection."""
    candidate_ctx = generation.context(ctx, str(journal["transaction_id"]))
    candidate = identity.committed_payload(Path(candidate_ctx.executable))
    if candidate is None:
        raise errors.RecoveryStateError("payload recovery candidate projection identity is invalid")
    if candidate.release != journal["version"] or candidate.release_receipt_sha256 != journal.get(
        "receipt_sha256"
    ):
        raise errors.RecoveryStateError("payload recovery candidate does not match the transaction")
    return candidate


def _installed_matches_transaction(
    installed: Mapping[str, object],
    *,
    journal: Mapping[str, object],
    candidate: identity.LoadedPayloadIdentity,
    command_path: str,
) -> bool:
    """Return whether finalized state proves this exact candidate transaction."""
    return (
        installed.get("transaction_id") == journal["transaction_id"]
        and installed.get("version") == candidate.release
        and installed.get("receipt_sha256") == candidate.release_receipt_sha256
        and installed.get("command") == command_path
    )


def _session(
    runtime: Mapping[str, object] | None,
    projection: identity.LoadedPayloadIdentity,
) -> tuple[object, object] | None:
    """Return the handoff session of one accepting runtime that serves the verified projection.

    The session is its state and the transaction that it names. A runtime that does not
    answer, serves another payload or does not admit requests has none.
    """
    if (
        runtime is None
        or not identity.runtime_payload_matches(runtime, projection.handoff())
        or runtime.get("accepting") is not True
        or runtime.get("draining") is not False
    ):
        return None
    return runtime.get("handoff_state"), runtime.get("handoff_transaction_id")


def _runtime_matches_projection(
    runtime: Mapping[str, object] | None,
    projection: identity.LoadedPayloadIdentity,
) -> bool:
    """Return whether one accepting runtime serves the verified projection.

    It reads every session in which a listener owns admission, a handoff in flight among
    them: it says which payload answers, not that the payload's listener will stay.
    """
    session = _session(runtime, projection)
    return session is not None and session[0] in {"idle", "serving", "finalized"}


def _candidate_committed(
    runtime: Mapping[str, object] | None,
    candidate: identity.LoadedPayloadIdentity,
) -> bool:
    """Return whether the candidate's listener serves for good.

    A listener that the supervisor started is idle. One that a handoff created shows
    ``serving`` until its predecessor tells it to finalize, and that predecessor may still
    abort it; from that message on it shows ``finalized``. The predecessor can still fail
    while it reads the successor's answer to that message, and this snapshot cannot tell
    that moment from a finished handoff.
    """
    session = _session(runtime, candidate)
    return session is not None and session[0] in {"idle", "finalized"}


def _prior_at_rest(
    runtime: Mapping[str, object] | None,
    prior: identity.LoadedPayloadIdentity,
    *,
    transaction_id: object,
) -> bool:
    """Return whether the prior generation's listener serves with no handoff in flight or done.

    It is idle, or it shows ``finalized`` with the transaction of the handoff that created
    it. A process that has handed the journal's transaction off answers a health read on a
    connection that it accepted before its accept loop stopped: it shows ``serving`` while
    that handoff is in flight and ``finalized`` with the journal's transaction while it
    serves out its lease, and neither is at rest.
    """
    session = _session(runtime, prior)
    if session is None:
        return False
    state, transaction = session
    return state == "idle" or (state == "finalized" and transaction != transaction_id)


def _rollback_materialized(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    runtime: Mapping[str, object] | None,
    bind_terminal: Callable[[runtime_context.RuntimeContext], None],
    discard_native: Callable[[runtime_context.RuntimeContext], None],
) -> dict[str, object]:
    """Discard a candidate that never became the proven serving runtime."""
    previous = completion.prior_selection(journal)
    selection = generation.read(ctx)
    if completion.reuses_retained_generation(journal):
        if (
            previous is not None
            and selection == previous
            and not (records.transaction_root(ctx) / "rollback").exists()
        ):
            _require_unchanged_prior_terminal(ctx, generation_id=previous.active, runtime=runtime)
            return completion.complete_transaction(ctx, journal, outcome="rolled_back")
        # A materialized transaction requested no handoff: nothing is pending to wait for.
        return _restore_prior_generation(
            ctx,
            journal=journal,
            previous=_prior_generation_at_rest(ctx, journal=journal, runtime=runtime),
            bind_terminal=bind_terminal,
        )
    if previous is None:
        completion.admit_prior_projection(ctx, journal, previous)
        # A missing health response does not prove no registered or starting
        # native service. Stop it while journal and payload still prove ownership.
        discard_native(generation.context(ctx, str(journal["transaction_id"])))
    completion.restore_prior_projection(ctx, journal, previous)
    if previous is not None:
        bind_terminal(generation.require_control_context(ctx))
    return completion.complete_transaction(ctx, journal, outcome="rolled_back")


def _require_unchanged_prior_terminal(
    ctx: runtime_context.InstallationContext,
    *,
    generation_id: str,
    runtime: Mapping[str, object] | None,
) -> None:
    """Prove the unselected reverse candidate changed no terminal authority."""
    prior_ctx = generation.context(ctx, generation_id)
    prior = identity.committed_payload(Path(prior_ctx.executable))
    if prior is None:
        raise errors.RecoveryStateError(
            "payload recovery prior selected generation identity is invalid"
        )
    try:
        installed = records.read_installed(ctx)
        installed_command = records.require_command(installed) if installed is not None else None
    except errors.InstallError as exc:
        raise errors.RecoveryStateError(str(exc)) from exc
    if installed is None or not (
        installed.get("transaction_id") == generation_id
        and installed.get("version") == prior.release
        and installed.get("receipt_sha256") == prior.release_receipt_sha256
    ):
        raise errors.RecoveryStateError(
            "payload recovery installed state does not match the prior selected generation"
        )
    if (
        installed_command != ctx.command
        or command.status(Path(installed_command), Path(prior_ctx.executable)).get("state")
        != "owned"
    ):
        raise errors.RecoveryStateError(
            "payload recovery command does not match the prior selected generation"
        )
    if not _runtime_matches_projection(runtime, prior):
        raise errors.RecoveryStateError(
            "payload recovery runtime does not match the prior selected generation"
        )


def _prior_generation_at_rest(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    runtime: Mapping[str, object] | None,
) -> generation.Selection:
    """Return the prior selection, proved to serve at rest on this snapshot.

    No handoff is in flight, and none of the journal's transaction is done.
    """
    previous = completion.prior_selection(journal)
    if previous is None or not generation.path(ctx, previous.active).is_dir():
        raise errors.RecoveryStateError("payload recovery prior selected generation is unavailable")
    previous_ctx = generation.context(ctx, previous.active)
    identity_before = identity.committed_payload(Path(previous_ctx.executable))
    if identity_before is None or not _prior_at_rest(
        runtime, identity_before, transaction_id=journal["transaction_id"]
    ):
        raise errors.RecoveryStateError(
            "payload recovery runtime does not match the prior selected generation"
        )
    return previous


def _restore_prior_generation(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    previous: generation.Selection,
    bind_terminal: Callable[[runtime_context.RuntimeContext], None],
) -> dict[str, object]:
    """Restore the exact prior projection and bind its proven live runtime."""
    completion.restore_prior_projection(ctx, journal, previous)
    bind_terminal(generation.require_control_context(ctx))
    return completion.complete_transaction(ctx, journal, outcome="rolled_back")
