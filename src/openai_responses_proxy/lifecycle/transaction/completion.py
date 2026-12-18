"""Persist transaction terminal effects before disposing exact owned inputs.

One owner selects retained generations, restores prior projections, records
terminal authority and resumes cleanup without replaying completed effects.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import context as runtime_context
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import projection
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import identity

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from openai_responses_proxy.json_value import JsonObject


def close_finalized(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    bind_terminal: Callable[[runtime_context.RuntimeContext], None] | None,
) -> dict[str, object]:
    """Remove transaction residue only after finalized state proves the candidate."""
    _select_retention(ctx, journal=journal)
    if bind_terminal is not None:
        bind_terminal(generation.require_control_context(ctx))
    return complete_transaction(ctx, journal, outcome="finalized")


def finalize_installation(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
    runtime: Mapping[str, object],
    bind_terminal: Callable[[runtime_context.RuntimeContext], None] | None,
) -> dict[str, object]:
    """Record one serving installation and close its retained transaction."""
    installed = {
        "schema_version": records.INSTALLED_RELEASE_STATE_SCHEMA,
        "version": journal["version"],
        "receipt_sha256": journal["receipt_sha256"],
        "transaction_id": journal["transaction_id"],
        "command": ctx.command,
        "runtime": dict(runtime),
    }
    owned_files.write_bytes(
        records.installed_path(ctx),
        digest.canonical_json(installed),
        mode=0o600,
    )
    return close_finalized(ctx, journal=journal, bind_terminal=bind_terminal)


def _retained_predecessor(ctx: runtime_context.InstallationContext, previous: str) -> str:
    """Return the predecessor generation only while its payload directory still exists."""
    if not generation.path(ctx, previous).is_dir():
        raise errors.InstallError("predecessor payload generation is unavailable")
    return previous


def _select_retention(
    ctx: runtime_context.InstallationContext,
    *,
    journal: Mapping[str, object],
) -> generation.Selection:
    """Select final retained generations without pruning recovery material."""
    try:
        active = str(journal["transaction_id"])
        previous_generation = journal.get("previous_generation")
        if journal["fresh"] is True or previous_generation is None:
            selection = generation.Selection(active, None)
        else:
            selection = generation.Selection(
                active, _retained_predecessor(ctx, str(previous_generation))
            )
        generation.select(ctx, active=selection.active, predecessor=selection.predecessor)
    except errors.InstallError:
        records.write_journal(
            ctx,
            transaction_id=str(journal["transaction_id"]),
            version=str(journal["version"]),
            receipt_sha256=str(journal["receipt_sha256"]),
            state="recovery_required",
            fresh=bool(journal["fresh"]),
            previous_generation=(
                str(journal["previous_generation"])
                if journal.get("previous_generation") is not None
                else None
            ),
            previous_predecessor=(
                str(journal["previous_predecessor"])
                if journal.get("previous_predecessor") is not None
                else None
            ),
            phase="activated",
            reason="finalization failed",
            files=records.removal_files(journal),
            snapshot_sha256=str(journal["snapshot_sha256"]),
        )
        raise
    else:
        return selection


def prior_selection(journal: Mapping[str, object]) -> generation.Selection | None:
    """Decode the exact generation pair owned before this transaction."""
    previous = journal.get("previous_generation")
    predecessor = journal.get("previous_predecessor")
    return (
        generation.Selection(str(previous), str(predecessor) if predecessor is not None else None)
        if previous is not None
        else None
    )


def admit_prior_projection(
    ctx: runtime_context.InstallationContext,
    journal: Mapping[str, object],
    previous: generation.Selection | None,
) -> tuple[generation.Selection | None, command.Snapshot]:
    """Prove selector and command restoration before any native or file effect.

    A first installation had no selection before it: once its candidate's command is
    detached, what it restores is a command path with nothing at it.
    """
    selection = generation.read(ctx)
    candidate = str(journal["transaction_id"])
    selected_candidate = generation.Selection(candidate, previous.active if previous else None)
    if selection not in {previous, selected_candidate}:
        raise errors.RecoveryStateError("payload transaction selection changed")
    snapshot = command.read_snapshot(
        records.transaction_root(ctx) / "rollback",
        expected_sha256=str(journal["snapshot_sha256"]),
    )
    if selection != previous:
        command.require_detachable(
            Path(ctx.command), Path(generation.context(ctx, candidate).executable), snapshot
        )
    elif previous is None:
        command.require_absent(Path(ctx.command))
    else:
        command.require_restorable(
            Path(ctx.command), Path(generation.require_control_context(ctx).executable), snapshot
        )
    return selection, snapshot


def restore_prior_projection(
    ctx: runtime_context.InstallationContext,
    journal: Mapping[str, object],
    previous: generation.Selection | None,
) -> None:
    """Resume exact selector and command restoration as independent durable effects."""
    selection, snapshot = admit_prior_projection(ctx, journal, previous)
    candidate = str(journal["transaction_id"])
    if selection != previous:
        command.detach(
            Path(ctx.command), Path(generation.context(ctx, candidate).executable), snapshot
        )
        if previous is None:
            generation.clear(ctx)
        else:
            generation.select(ctx, active=previous.active, predecessor=previous.predecessor)
    if previous is None:
        command.require_absent(Path(ctx.command))
    else:
        command.restore(
            Path(ctx.command), Path(generation.require_control_context(ctx).executable), snapshot
        )


def reuses_retained_generation(journal: Mapping[str, object]) -> bool:
    """Return whether a reverse transition targets the selected predecessor itself."""
    return journal.get("transaction_id") == journal.get("previous_predecessor")


def complete_transaction(
    ctx: runtime_context.InstallationContext,
    journal: Mapping[str, object],
    *,
    outcome: Literal["closed", "rolled_back", "finalized"],
) -> dict[str, object]:
    """Persist terminal effects before deleting any recovery input."""
    terminal = {key: value for key, value in journal.items() if key not in {"phase", "reason"}}
    terminal["state"] = outcome
    if outcome != "rolled_back":
        terminal.pop("files", None)
    records.store_journal(ctx, terminal)
    return finish_cleanup(ctx, terminal)


def _purged_release(ctx: runtime_context.InstallationContext) -> tuple[object, object]:
    """Return the release and the receipt digest that the journal of a purge names.

    The installed record names them. Without it the selected generation's own manifest does,
    and without a selection nothing says which release the store's generations belong to.
    """
    installed = records.read_installed(ctx)
    if installed is not None:
        return records.require_version(installed), installed["receipt_sha256"]
    selection = generation.read(ctx)
    if selection is None:
        raise errors.InstallError(
            "payload generations have neither a selector nor an installed record; "
            "their content is preserved"
        )
    manifest = owned_files.read_json_object(
        projection.payload_manifest_path(generation.context(ctx, selection.active)),
        "installed payload manifest",
    )
    release = manifest.get("release")
    receipt_sha256 = manifest.get("release_receipt_sha256")
    if not isinstance(release, str) or not release or not digest.is_sha256(receipt_sha256):
        raise errors.InstallError("installed payload manifest is invalid")
    return release, receipt_sha256


def purge(ctx: runtime_context.InstallationContext) -> dict[str, object]:
    """Record exact disposal authority after supervision and processes have exited."""
    if records.status(ctx) is not None:
        raise errors.RecoveryRequiredError("complete payload recovery before uninstalling")
    root = Path(ctx.install_dir)
    owned = generation.owned_contexts(ctx)
    # Nothing is written before a refusal here or in the reading of the release: a journal that
    # named the installed record alone would remove the record and only then stop at the content
    # that it does not know.
    if not owned:
        raise errors.InstallError(
            "the install directory holds no payload generation that this product owns; "
            "its content is preserved"
        )
    version, receipt_sha256 = _purged_release(ctx)
    files: JsonObject = {}
    for selected in owned:
        payload_root = Path(selected.payload_dir)
        for relative, expected in projection.owned_payload_files(selected).items():
            files[(payload_root / relative).relative_to(root).as_posix()] = expected
    for target in (generation.selector_path(ctx), records.installed_path(ctx)):
        if target.exists() or target.is_symlink():
            relative = target.relative_to(root).as_posix()
            files[relative] = digest.sha256_file(
                owned_files.regular_file(root, relative, "payload removal")
            )
    journal: JsonObject = {
        "schema_version": records.TRANSACTION_JOURNAL_SCHEMA,
        "transaction_id": uuid.uuid4().hex,
        "version": version,
        "receipt_sha256": receipt_sha256,
        "fresh": False,
        "state": "purged",
        "files": files,
    }
    records.removal_files(journal)
    records.store_journal(ctx, journal)
    return finish_cleanup(ctx, journal)


def finish_cleanup(
    ctx: runtime_context.InstallationContext, journal: Mapping[str, object]
) -> dict[str, object]:
    """Resume only disposal; terminal projections and supervision remain unchanged."""
    _remove_stale_root_temporaries(ctx)
    match journal["state"]:
        case "purged":
            files = records.removal_files(journal)
            root = Path(ctx.install_dir)
            # Detach selection before any generation can become partially absent.
            selector = identity.PAYLOAD_SELECTOR_FILENAME
            if selector in files:
                projection.purge_owned_files(root, {selector: files[selector]})
            remaining = projection.purge_owned_files(root, files)
            if remaining:
                raise errors.InstallError(
                    "unknown install content remains: " + ", ".join(remaining)
                )
        case "finalized":
            selection = generation.read(ctx)
            if selection is None or selection.active != journal["transaction_id"]:
                raise errors.RecoveryStateError("finalized transaction selection changed")
            if "files" not in journal:
                journal = {**journal, "files": generation.disposal_files(ctx, selection)}
                records.store_journal(ctx, journal)
            generation.prune(ctx, selection, records.removal_files(journal))
        case "rolled_back":
            if not reuses_retained_generation(journal):
                candidate = str(journal["transaction_id"])
                prefix = f"{generation.GENERATIONS_DIRNAME}/{candidate}/"
                generation.remove(
                    ctx,
                    candidate,
                    {
                        name.removeprefix(prefix): expected
                        for name, expected in records.removal_files(journal).items()
                    },
                )
            install = Path(ctx.install_dir)
            if journal["fresh"] is True and install.is_dir() and not any(install.iterdir()):
                install.rmdir()
        case "closed":
            pass
        case _:
            raise errors.RecoveryStateError("payload transaction is not terminal")
    _remove_transaction_root(ctx, snapshot_sha256=journal.get("snapshot_sha256"))
    try:
        records.journal_path(ctx).unlink()
    except OSError as exc:
        raise errors.InstallError("payload transaction cleanup failed") from exc
    return {
        "transaction_id": journal["transaction_id"],
        "version": journal["version"],
        "state": journal["state"],
    }


def _remove_stale_root_temporaries(ctx: runtime_context.InstallationContext) -> None:
    """Remove what killed writes of the control root's own metadata files left behind.

    The selector and the installed record are written beside the generations, so no
    generation removal and no purge inventory reaches their temporary files. Only a
    temporary named for one of them whose writer no longer exists is removed.
    """
    install = Path(ctx.install_dir)
    if not install.exists():
        return
    owned_files.remove_stale_temporaries(install, generation.SELECTOR_FILENAME)
    owned_files.remove_stale_temporaries(install, records.installed_path(ctx).name)


def _require_real_directory(root: Path) -> None:
    """Refuse a transaction root that a link or a non-directory replaced."""
    if root.is_symlink() or not root.is_dir():
        raise errors.InstallError("payload transaction root is not a real directory")


def _remove_transaction_root(
    ctx: runtime_context.InstallationContext, *, snapshot_sha256: object = None
) -> None:
    root = records.transaction_root(ctx)
    if not root.exists() and not root.is_symlink():
        return
    try:
        _require_real_directory(root)
        relative = f"rollback/{command.SNAPSHOT_FILENAME}"
        files = {relative: str(snapshot_sha256)} if snapshot_sha256 is not None else {}
        projection.remove_empty_owned_directories(root, {relative})
        remaining = projection.purge_owned_files(root, files)
    except (OSError, errors.InstallError) as exc:
        raise errors.InstallError("payload transaction cleanup failed") from exc
    if remaining:
        raise errors.InstallError("unknown transaction content remains: " + ", ".join(remaining))
    if root.exists():
        raise errors.InstallError("payload transaction cleanup did not remove the transaction")
