"""Payload transaction disposal behavior and ownership contracts."""

from __future__ import annotations

import json
import multiprocessing
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import generation as payload_generation
from openai_responses_proxy.lifecycle import projection as payload_projection
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.transaction import completion as transaction_completion
from openai_responses_proxy.lifecycle.transaction import execution as payload_transaction
from openai_responses_proxy.serving import digest as payload_digest
from openai_responses_proxy.serving import identity as listener_identity
from openai_responses_proxy.serving import inventory
from tests.lifecycle.fixtures import begin_transaction
from tests.lifecycle.fixtures import control_root
from tests.lifecycle.fixtures import install_context
from tests.lifecycle.fixtures import install_payload
from tests.lifecycle.fixtures import listing_with_digests
from tests.lifecycle.fixtures import released_artifact
from tests.lifecycle.fixtures import root_level_payload
from tests.lifecycle.transaction.fixtures import _recover_without_binding
from tests.lifecycle.transaction.fixtures import _retained_carrier_snapshot
from tests.lifecycle.transaction.fixtures import recover_transaction
from tests.lifecycle.transaction.fixtures import recovery_runtime

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def test_nonfresh_rollback_without_retained_snapshot_only_closes_transaction(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.2", mocker=mocker)
    transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    # The commit created the root and stopped before its rollback directory.
    Path(records.transaction_root(ctx)).mkdir(mode=0o700)

    transaction.rollback()

    assert not Path(records.transaction_root(ctx)).exists()
    transaction.rollback()


@pytest.mark.parametrize("previous_release", [None, "1.2.2"])
@pytest.mark.parametrize("phase", ["prepared", "materialized", "activated"])
def test_rollback_retries_cleanup_before_becoming_terminal(
    tmp_path: Path, previous_release: str | None, phase: str, *, mocker: MockerFixture
) -> None:
    """A failed cleanup remains retryable and cannot consume a later journal."""
    ctx = install_context(tmp_path)
    if previous_release is not None:
        install_payload(ctx, previous_release, mocker=mocker)
    selection = payload_generation.read(ctx)
    installed = records.read_installed(ctx)
    transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    if phase != "prepared":
        transaction.commit_projection()
    if phase == "activated":
        transaction.activate()
    cleanup = mocker.patch.object(
        transaction_completion,
        "_remove_transaction_root",
        side_effect=errors.InstallError("payload transaction cleanup failed"),
    )

    with pytest.raises(errors.InstallError, match="cleanup failed"):
        transaction.rollback()

    assert records.journal_path(ctx).is_file()
    assert payload_generation.read(ctx) == selection
    assert records.read_installed(ctx) == installed
    assert not Path(transaction.context.payload_dir).exists()
    mocker.stop(cleanup)

    transaction.rollback()

    assert not records.transaction_root(ctx).exists()
    assert payload_generation.read(ctx) == selection
    assert records.read_installed(ctx) == installed
    pending = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    journal = records.journal_path(ctx).read_bytes()
    transaction.rollback()
    assert records.journal_path(ctx).read_bytes() == journal
    pending.rollback()


@pytest.mark.parametrize("previous_release", [None, "1.2.2"])
@pytest.mark.parametrize("outcome", ["rolled_back", "finalized"])
@pytest.mark.parametrize("interruption", ["snapshot", "root", "journal"])
def test_recovery_finishes_interrupted_terminal_cleanup(
    tmp_path: Path,
    previous_release: str | None,
    outcome: str,
    interruption: str,
    *,
    mocker: MockerFixture,
) -> None:
    """Recovery survives a removed snapshot without reapplying terminal effects."""
    ctx = install_context(tmp_path)
    if previous_release is not None:
        install_payload(ctx, previous_release, mocker=mocker)
    transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    transaction.commit_projection()
    transaction.activate()
    projected = listener_identity.committed_payload(Path(transaction.context.executable))
    assert projected is not None
    runtime = recovery_runtime(projected, projected)
    root = records.transaction_root(ctx)
    remove_directory = Path.rmdir
    unlink = Path.unlink

    def interrupt_cleanup(path: Path) -> None:
        remove_directory(path)
        if interruption == "root" and path == root:
            raise PermissionError("interrupted terminal cleanup")

    def interrupt_journal(path: Path, *, missing_ok: bool = False) -> None:
        if interruption == "journal" and path == records.journal_path(ctx):
            raise PermissionError("interrupted terminal cleanup")
        unlink(path, missing_ok=missing_ok)
        if interruption == "snapshot" and path == root / "rollback" / command.SNAPSHOT_FILENAME:
            raise PermissionError("interrupted terminal cleanup")

    cleanup = mocker.patch.object(Path, "rmdir", autospec=True, side_effect=interrupt_cleanup)
    journal_cleanup = mocker.patch.object(
        Path, "unlink", autospec=True, side_effect=interrupt_journal
    )
    finish = (
        (lambda: transaction.finalize(runtime)) if outcome == "finalized" else transaction.rollback
    )
    with pytest.raises(errors.InstallError, match="cleanup failed"):
        finish()
    selection = payload_generation.read(ctx)
    installed = records.read_installed(ctx)
    mocker.stop(cleanup)
    mocker.stop(journal_cleanup)
    journal = records.journal_path(ctx).read_bytes()
    with pytest.raises(errors.RecoveryRequiredError, match="complete payload recovery"):
        begin_transaction(ctx, released_artifact("1.2.4"), mocker=mocker)
    assert records.journal_path(ctx).read_bytes() == journal

    recovery = multiprocessing.get_context("spawn").Process(
        target=_recover_without_binding, args=(ctx, outcome)
    )
    recovery.start()
    try:
        recovery.join(timeout=30)
        assert recovery.exitcode == 0
    finally:
        if recovery.is_alive():
            recovery.kill()
            recovery.join()
        recovery.close()

    assert payload_generation.read(ctx) == selection
    assert records.read_installed(ctx) == installed
    assert not root.exists()
    assert not records.journal_path(ctx).exists()
    assert recover_transaction(ctx, runtime=None) == {"state": "not_required"}


def test_purge_recovery_uses_its_inventory_in_a_fresh_process(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    """Disposal authority survives the controller and its selected executable."""
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    executable = Path(ctx.executable)
    unlink = Path.unlink

    def interrupt(path: Path, *, missing_ok: bool = False) -> None:
        unlink(path, missing_ok=missing_ok)
        if path == executable:
            raise PermissionError("interrupted payload disposal")

    failure = mocker.patch.object(Path, "unlink", interrupt)
    with pytest.raises(errors.InstallError, match="purge failed"):
        transaction_completion.purge(ctx)
    mocker.stop(failure)
    assert not executable.exists()
    recovery = multiprocessing.get_context("spawn").Process(
        target=_recover_without_binding, args=(ctx, "purged")
    )
    recovery.start()
    try:
        recovery.join(timeout=30)
        assert recovery.exitcode == 0
    finally:
        if recovery.is_alive():
            recovery.kill()
            recovery.join()
        recovery.close()
    assert not Path(ctx.install_dir).exists()
    assert records.status(ctx) is None


@pytest.mark.parametrize(
    ("content", "refusal"),
    [
        ("root-level payload", "holds no payload generation that this product owns"),
        ("empty control root", "holds no payload generation that this product owns"),
        ("generations alone", "have neither a selector nor an installed record"),
    ],
)
def test_purge_refuses_a_control_root_without_an_owned_generation(
    tmp_path: Path, content: str, refusal: str, *, mocker: MockerFixture
) -> None:
    """A manifest alone proves no removal: nothing is recorded and every byte stays."""
    ctx = control_root(tmp_path)
    if content == "root-level payload":
        root_level_payload(ctx, mocker=mocker)
        records.installed_path(ctx).unlink()
    elif content == "generations alone":
        install_payload(install_context(tmp_path), mocker=mocker)
        records.installed_path(ctx).unlink()
        payload_generation.clear(ctx)
    else:
        Path(ctx.install_dir).mkdir(parents=True)
    before = listing_with_digests(tmp_path)

    with pytest.raises(errors.InstallError, match=refusal) as refused:
        transaction_completion.purge(ctx)

    assert "preserved" in str(refused.value)
    assert listing_with_digests(tmp_path) == before
    assert records.status(ctx) is None


def test_purge_of_a_selected_generation_reads_its_release_from_its_own_manifest(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    """A lost installed record does not keep an operator from removing a selected payload."""
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.3", mocker=mocker)
    records.installed_path(ctx).unlink()

    assert transaction_completion.purge(ctx) == {
        "transaction_id": mocker.ANY,
        "version": "1.2.3",
        "state": "purged",
    }
    assert not Path(ctx.install_dir).exists()
    assert records.status(ctx) is None


def test_purge_refuses_a_damaged_manifest_before_any_journal_and_resumes(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.3", mocker=mocker)
    records.installed_path(ctx).unlink()
    manifest_path = payload_projection.payload_manifest_path(ctx)
    original = manifest_path.read_bytes()
    manifest = json.loads(original)
    manifest["release"] = "not-a-release"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    before = listing_with_digests(tmp_path)

    with pytest.raises(errors.InstallError, match="manifest"):
        transaction_completion.purge(ctx)

    assert listing_with_digests(tmp_path) == before
    assert not records.journal_path(ctx).exists()

    manifest_path.write_bytes(original)
    assert transaction_completion.purge(ctx) == {
        "transaction_id": mocker.ANY,
        "version": "1.2.3",
        "state": "purged",
    }
    assert not Path(ctx.install_dir).exists()
    assert records.status(ctx) is None


def test_pending_transaction_retains_exclusive_removal_authority(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    """Purge cannot replace a live transaction's journal or installed selection."""
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    pending = begin_transaction(ctx, released_artifact("1.2.4"), mocker=mocker)
    before = records.journal_path(ctx).read_bytes()
    with pytest.raises(errors.RecoveryRequiredError, match="recovery"):
        transaction_completion.purge(ctx)
    assert records.journal_path(ctx).read_bytes() == before
    pending.rollback()


@pytest.mark.parametrize(
    "corruption",
    ["empty", "generation", "unknown", "digest", "state", "transaction_root"],
)
def test_removal_authority_is_validated_before_disposal(
    tmp_path: Path, corruption: str, *, mocker: MockerFixture
) -> None:
    """Only a canonical terminal inventory grants deletion of recorded bytes."""
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    failure = mocker.patch.object(
        payload_projection, "purge_owned_files", side_effect=errors.InstallError("interrupted")
    )
    with pytest.raises(errors.InstallError, match="interrupted"):
        transaction_completion.purge(ctx)
    mocker.stop(failure)
    journal = records.read_journal(ctx)
    files = journal["files"]
    assert isinstance(files, dict)
    match corruption:
        case "empty":
            journal["files"] = {}
        case "generation":
            files[f"generations/not-a-generation/{inventory.EXECUTABLE}"] = "0" * 64
        case "unknown":
            files["operator.txt"] = "0" * 64
        case "digest":
            files[next(iter(files))] = "invalid"
        case "state":
            journal["state"] = "closed"
        case "transaction_root":
            records.transaction_root(ctx).mkdir()
        case _:
            raise AssertionError(f"unexpected corruption {corruption}")
    records.journal_path(ctx).write_bytes(payload_digest.canonical_json(journal))
    before = _retained_carrier_snapshot(Path(ctx.install_dir), tmp_path / "unrelated")

    with pytest.raises(errors.RecoveryStateError):
        _recover_without_binding(ctx, "purged")

    assert _retained_carrier_snapshot(Path(ctx.install_dir), tmp_path / "unrelated") == before


@pytest.mark.parametrize("replacement", ["file", "symlink", "unknown", "empty_directory"])
def test_purge_recovery_preserves_unowned_replacements(
    tmp_path: Path, replacement: str, *, mocker: MockerFixture
) -> None:
    """An interrupted purge never expands its original byte or directory ownership."""
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    failure = mocker.patch.object(
        payload_projection, "purge_owned_files", side_effect=errors.InstallError("interrupted")
    )
    with pytest.raises(errors.InstallError, match="interrupted"):
        transaction_completion.purge(ctx)
    mocker.stop(failure)
    retained = Path(ctx.executable)
    expected = b"operator data"
    if replacement == "file":
        retained.write_bytes(expected)
    elif replacement == "symlink":
        external = tmp_path / "external"
        external.write_bytes(expected)
        retained.unlink()
        retained.symlink_to(external)
    else:
        retained = Path(ctx.payload_dir, "bin", "operator")
        if replacement == "unknown":
            retained.write_bytes(expected)
        else:
            retained.mkdir()

    with pytest.raises(errors.InstallError):
        _recover_without_binding(ctx, "purged")

    if replacement == "empty_directory":
        assert retained.is_dir()
    else:
        assert retained.read_bytes() == expected
    pending = records.status(ctx)
    assert pending is not None
    assert pending["state"] == "purged"


@pytest.mark.parametrize("restart", [False, True])
def test_snapshot_failure_cleanup_remains_retryable(
    tmp_path: Path, *, restart: bool, mocker: MockerFixture
) -> None:
    """An incomplete snapshot has no rollback authority and needs only disposal."""
    ctx = control_root(tmp_path)
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    snapshot = mocker.patch.object(
        command, "write_snapshot", side_effect=errors.InstallError("snapshot failed")
    )
    root = records.transaction_root(ctx)
    remove_directory = Path.rmdir

    def deny_cleanup(path: Path) -> None:
        if path == root:
            raise PermissionError("cleanup failed")
        remove_directory(path)

    cleanup = mocker.patch.object(Path, "rmdir", autospec=True, side_effect=deny_cleanup)
    with pytest.raises(errors.InstallError, match="cleanup failed"):
        transaction.commit_projection()
    mocker.stop(cleanup)
    mocker.stop(snapshot)

    if restart:
        _recover_without_binding(ctx, "closed")
    else:
        transaction.rollback()

    assert records.status(ctx) is None
    assert not Path(ctx.install_dir).exists()
    assert not Path(ctx.command).exists()


@pytest.mark.parametrize("operation", ["activate", "preserve"])
def test_disposal_hold_cannot_reopen_a_terminal_transaction(
    tmp_path: Path, operation: str, *, mocker: MockerFixture
) -> None:
    """A surviving controller cannot overwrite a durable terminal outcome."""
    ctx = control_root(tmp_path)
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    transaction.commit_projection()
    root = records.transaction_root(ctx)
    remove_directory = Path.rmdir

    def deny_cleanup(path: Path) -> None:
        if path == root:
            raise PermissionError("cleanup failed")
        remove_directory(path)

    cleanup = mocker.patch.object(Path, "rmdir", autospec=True, side_effect=deny_cleanup)
    with pytest.raises(errors.InstallError, match="transaction cleanup failed"):
        transaction.rollback()
    journal = records.journal_path(ctx).read_bytes()
    mocker.stop(cleanup)
    action = (
        transaction.activate
        if operation == "activate"
        else lambda: transaction.preserve_for_recovery("controller outcome unknown")
    )

    with pytest.raises(errors.InstallError, match="terminal"):
        action()

    assert records.journal_path(ctx).read_bytes() == journal
    transaction.rollback()


def test_recovery_cleans_a_finalized_transaction_without_rolling_back(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.2", mocker=mocker)
    candidate = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    candidate.commit_projection()
    candidate_identity = listener_identity.committed_payload(Path(candidate.context.executable))
    assert candidate_identity is not None
    runtime = recovery_runtime(candidate_identity, candidate_identity)
    installed = {
        "schema_version": records.INSTALLED_RELEASE_STATE_SCHEMA,
        "version": "1.2.3",
        "receipt_sha256": candidate.receipt_sha256,
        "transaction_id": json.loads(Path(records.journal_path(ctx)).read_text(encoding="utf-8"))[
            "transaction_id"
        ],
        "command": ctx.command,
        "runtime": runtime,
    }
    Path(records.installed_path(ctx)).write_bytes(payload_digest.canonical_json(installed))
    candidate_bytes = Path(ctx.executable).read_bytes()

    result = recover_transaction(ctx, runtime=runtime)

    assert result["state"] == "finalized"
    assert Path(ctx.executable).read_bytes() == candidate_bytes
    assert not Path(records.transaction_root(ctx)).exists()


def test_finalize_reports_cleanup_failure_without_erasing_success_state(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path)
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    transaction.commit_projection()
    transaction.activate()
    root = records.transaction_root(ctx)
    remove_directory = Path.rmdir

    def deny_cleanup(path: Path) -> None:
        if path == root:
            raise OSError("cleanup blocked at /Users/private/transaction")
        remove_directory(path)

    mocker.patch.object(Path, "rmdir", autospec=True, side_effect=deny_cleanup)

    with pytest.raises(errors.InstallError, match="cleanup failed") as raised:
        transaction.finalize({"pid": 123})
    assert "/Users/private/transaction" not in str(raised.value)

    assert Path(records.installed_path(ctx)).is_file()
    assert Path(records.journal_path(ctx)).is_file()


def test_finalization_journal_omits_private_failure_details(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path)
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    transaction.commit_projection()
    transaction.activate()
    mocker.patch.object(
        payload_generation,
        "select",
        side_effect=errors.InstallError("selection failed at /Users/private/payload"),
    )

    with pytest.raises(errors.InstallError, match="selection failed"):
        transaction.finalize({"pid": 123})

    journal = records.read_journal(ctx)
    assert journal["state"] == "recovery_required"
    assert journal["reason"] == "finalization failed"
    assert "/Users/private/payload" not in Path(records.journal_path(ctx)).read_text(
        encoding="utf-8"
    )


def test_commit_and_cleanup_fail_closed_on_unproved_terminal_state(
    tmp_path: Path, subtests: pytest.Subtests, *, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path / "integrity")
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    mocker.patch.object(
        payload_projection,
        "verify_payload_manifest",
        return_value=(False, "tampered"),
    )
    with (
        subtests.test("integrity"),
        pytest.raises(
            errors.InstallError,
            match="committed payload integrity check failed: tampered",
        ),
    ):
        transaction.commit_projection()
    mocker.stopall()

    ctx = control_root(tmp_path / "rollback")
    transaction = begin_transaction(ctx, released_artifact(), mocker=mocker)
    mocker.patch.object(
        payload_transaction.payload_candidate,
        "write_projection",
        side_effect=OSError("write failed"),
    )
    mocker.patch.object(
        payload_transaction.PayloadTransaction,
        "rollback",
        side_effect=errors.InstallError("restore failed"),
    )
    with subtests.test("rollback"):
        with pytest.raises(
            errors.InstallError,
            match=(
                "payload commit failed: operating-system operation failed; "
                "rollback failed: restore failed"
            ),
        ) as raised:
            transaction.commit_projection()
        assert "write failed" not in str(raised.value)
    mocker.stopall()

    ctx = control_root(tmp_path / "cleanup")
    root = records.transaction_root(ctx)
    root.mkdir(parents=True)
    mocker.patch.object(Path, "rmdir", return_value=None)
    with (
        subtests.test("cleanup"),
        pytest.raises(errors.InstallError, match="cleanup did not remove"),
    ):
        transaction_completion._remove_transaction_root(ctx)
