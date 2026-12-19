"""Injected lifecycle failures: each one is bounded and recovers exactly.

The injected failures are those that task 12.5 of ``terminal-product-convergence`` left
open: a journal state that no release writes, a failed or interrupted durable write, and a
full disk.
"""

from __future__ import annotations

import contextlib
import errno
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import artifact
from openai_responses_proxy.lifecycle import control
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import install
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.transaction import completion
from openai_responses_proxy.lifecycle.transaction import execution
from openai_responses_proxy.serving import digest as payload_digest
from openai_responses_proxy.serving import identity
from tests.lifecycle.fixtures import begin_transaction
from tests.lifecycle.fixtures import healthy_status_dependencies
from tests.lifecycle.fixtures import install_context
from tests.lifecycle.fixtures import install_payload
from tests.lifecycle.fixtures import listing_with_digests
from tests.lifecycle.fixtures import released_artifact
from tests.lifecycle.fixtures import retained_rollback
from tests.lifecycle.transaction.fixtures import interrupted_transition
from tests.lifecycle.transaction.fixtures import recover_transaction
from tests.lifecycle.transaction.fixtures import recovery_runtime

if TYPE_CHECKING:
    from pytest_mock import MockerFixture
    from pytest_mock import MockType

    from openai_responses_proxy.json_value import ReadOnlyJsonObject
    from openai_responses_proxy.lifecycle import context as runtime_context


def test_a_journal_state_that_no_release_writes_is_refused_everywhere_and_preserved(
    tmp_path: Path, *, mocker: MockerFixture, subtests: pytest.Subtests
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.3", mocker=mocker)
    records.transaction_root(ctx).mkdir(mode=0o700)
    # A canonical journal of the current schema whose state alone is unknown.
    records.journal_path(ctx).write_bytes(
        payload_digest.canonical_json(
            {
                "schema_version": records.TRANSACTION_JOURNAL_SCHEMA,
                "transaction_id": "6" * 32,
                "version": "1.2.4",
                "receipt_sha256": "7" * 64,
                "fresh": False,
                "state": "committing",
                "files": {},
            }
        )
    )
    healthy_status_dependencies(ctx, mocker=mocker)
    candidate = released_artifact("1.2.4")
    mocker.patch.object(install.artifact, "admit", return_value=candidate)
    mocker.patch.object(
        artifact,
        "claim",
        return_value=(
            candidate.peek_blobs(),
            candidate.version,
            candidate.receipt_sha256,
            candidate.receipt,
            {},
        ),
    )
    before = listing_with_digests(tmp_path)

    with subtests.test(command="status"):
        assert control.status(ctx)["payload_transaction"] == {
            "state": "invalid",
            "detail": "payload transaction journal fields are invalid",
        }
    with (
        subtests.test(command="recover"),
        pytest.raises(errors.RecoveryStateError, match="journal fields are invalid"),
    ):
        control.recover(ctx)
    with (
        subtests.test(command="install"),
        pytest.raises(errors.RecoveryStateError, match="evidence is invalid"),
    ):
        install.install_asset(
            ctx, tmp_path / "release.tar.gz", trust_anchor=tmp_path / "allowed-signers"
        )
    with subtests.test(command="rollback"), pytest.raises(errors.RecoveryRequiredError):
        control.rollback(ctx, to_release="1.2.2")
    with (
        subtests.test(command="reload"),
        pytest.raises(errors.RecoveryStateError, match="evidence is invalid"),
    ):
        control.reload(ctx)

    assert listing_with_digests(tmp_path) == before


def test_every_journal_write_goes_through_the_journal_owner(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    journal = records.journal_path(ctx)
    write_bytes = owned_files.write_bytes
    store_journal = records.store_journal
    written: list[str] = []

    def observe_write(
        target: Path, content: bytes, *, mode: int = 0o644, root: Path | None = None
    ) -> None:
        if target == journal:
            written.append("journal")
        write_bytes(target, content, mode=mode, root=root)

    def observe_store(
        installation: runtime_context.InstallationContext, value: ReadOnlyJsonObject
    ) -> None:
        written.append("owner")
        store_journal(installation, value)

    mocker.patch.object(owned_files, "write_bytes", side_effect=observe_write)
    mocker.patch.object(records, "store_journal", side_effect=observe_store)
    interrupted_transition(
        ctx, mocker=mocker, reached="activated", reverse=True
    ).transaction.rollback()
    completion.purge(ctx)

    assert written
    assert written == ["owner", "journal"] * (len(written) // 2)


class _Disk:
    """Fail ``fsync`` at the k-th durable write, once or from then on as a full disk."""

    def __init__(self) -> None:
        self.writes = 0
        self.fail_at: int | None = None
        self.full = False
        self._fsync = os.fsync

    def arm(self, fail_at: int | None, *, full: bool) -> None:
        self.writes, self.fail_at, self.full = 0, fail_at, full

    def fsync(self, descriptor: int) -> None:
        self.writes += 1
        if self.fail_at is not None and (
            self.writes == self.fail_at or (self.full and self.writes > self.fail_at)
        ):
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        self._fsync(descriptor)


def _health(executable: str) -> dict[str, object]:
    """Return what the listener of one committed payload answers when it serves at rest."""
    committed = identity.committed_payload(Path(executable))
    assert committed is not None
    return recovery_runtime(committed, committed)


def _named(transaction_id: str, *, mocker: MockerFixture) -> MockType:
    naming = mocker.patch.object(execution, "uuid")
    naming.uuid4.return_value.hex = transaction_id
    return naming


def _prepare(root: Path, kind: str, *, mocker: MockerFixture) -> dict[str, object] | None:
    """Lay down the installation that the transition starts from; return its health."""
    if root.exists():
        shutil.rmtree(root)
    for directory in ("data", "commands"):
        (root / directory).mkdir(parents=True)
    ctx = install_context(root)
    if kind == "fresh":
        return None
    install_payload(ctx, "1.2.2", mocker=mocker)
    if kind == "reverse":
        naming = _named("9" * 32, mocker=mocker)
        upgrade = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
        mocker.stop(naming)
        upgrade.commit_projection()
        upgrade.activate()
        upgrade.finalize(_health(upgrade.context.executable))
    return _health(generation.require_control_context(ctx).executable)


def _transition(
    root: Path, kind: str, prior: dict[str, object] | None, *, mocker: MockerFixture
) -> tuple[BaseException | None, dict[str, object] | None]:
    """Drive one transition in the deployment controller's order.

    Return the failure that stopped it and the health that the listener then shows: the
    prior listener's until finalization, the candidate's from then on.
    """
    ctx = install_context(root)
    try:
        if kind == "reverse":
            transaction = execution.begin_rollback_transaction(ctx, retained_rollback(ctx))
        else:
            naming = _named("8" * 32, mocker=mocker)
            try:
                transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
            finally:
                mocker.stop(naming)
        transaction.commit_projection()
    except errors.InstallError as failure:
        return failure, prior
    try:
        transaction.activate()
    except errors.InstallError as failure:
        with contextlib.suppress(errors.InstallError):
            transaction.rollback()
        return failure, prior
    candidate = _health(transaction.context.executable)
    try:
        transaction.finalize(candidate)
    except errors.InstallError as failure:
        return failure, candidate
    return None, candidate


@pytest.mark.parametrize("kind", ["fresh", "upgrade", "reverse"])
@pytest.mark.parametrize("full", [False, True], ids=["once", "full-disk"])
def test_every_failed_durable_write_recovers_exactly(
    tmp_path: Path, *, kind: str, full: bool, mocker: MockerFixture, subtests: pytest.Subtests
) -> None:
    root = tmp_path / "installation"
    disk = _Disk()
    mocker.patch.object(owned_files.os, "fsync", side_effect=disk.fsync)
    prior = _prepare(root, kind, mocker=mocker)
    disk.arm(None, full=False)
    failure, _ = _transition(root, kind, prior, mocker=mocker)
    assert failure is None
    writes = disk.writes
    finalized = listing_with_digests(root)

    for fail_at in range(1, writes + 1):
        with subtests.test(write=fail_at):
            prior = _prepare(root, kind, mocker=mocker)
            before = listing_with_digests(root)
            disk.arm(fail_at, full=full)
            failure, health = _transition(root, kind, prior, mocker=mocker)
            disk.arm(None, full=False)
            assert isinstance(failure, errors.InstallError)

            result = recover_transaction(
                install_context(root), runtime=health, read_after_wait=lambda health=health: health
            )

            assert records.status(install_context(root)) is None
            expected = finalized if result["state"] == "finalized" else before
            assert result["state"] in {"not_required", "closed", "rolled_back", "finalized"}
            assert listing_with_digests(root) == expected


def _dead_writer() -> int:
    """Return the PID of a process that has exited and been reaped."""
    child = subprocess.Popen([sys.executable, "-c", ""], stdin=subprocess.DEVNULL)
    child.wait()
    return child.pid


def test_a_kill_inside_the_selector_write_leaves_nothing_that_refuses_an_install(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    root = tmp_path / "installation"
    assert _prepare(root, "fresh", mocker=mocker) is None
    ctx = install_context(root)
    install = Path(ctx.install_dir)
    transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    transaction.commit_projection()
    # The kill that activate's selector write interrupts leaves its temporary beside the
    # selector, and no selector.
    stale = install / f".{generation.SELECTOR_FILENAME}.tmp-{_dead_writer()}-{'a' * 32}"
    stale.write_bytes(b"partial")
    assert generation.read(ctx) is None

    result = recover_transaction(install_context(root), runtime=None)

    assert result["state"] == "rolled_back"
    assert not install.exists()
    # The dead writer's residue refuses no fresh installation.
    install_payload(install_context(root), "1.2.3", mocker=mocker)


def test_a_kill_inside_the_first_journal_write_is_swept_by_recovery(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    root = tmp_path / "installation"
    assert _prepare(root, "fresh", mocker=mocker) is None
    ctx = install_context(root)
    journal = records.journal_path(ctx)
    stale = journal.with_name(f".{journal.name}.tmp-{_dead_writer()}-{'b' * 32}")
    stale.write_bytes(b"partial")

    assert recover_transaction(install_context(root), runtime=None) == {"state": "not_required"}

    assert not stale.exists()


def test_commit_failure_and_rollback_failure_name_both_causes(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.2", mocker=mocker)
    transaction = begin_transaction(ctx, released_artifact("1.2.3"), mocker=mocker)
    mocker.patch.object(
        execution.payload_candidate,
        "prewarm",
        side_effect=errors.InstallError("prewarm refused"),
    )
    mocker.patch.object(
        completion,
        "restore_prior_projection",
        side_effect=errors.InstallError("restoration refused"),
    )

    with pytest.raises(errors.InstallError) as raised:
        transaction.commit_projection()

    message = str(raised.value)
    assert "payload commit failed: prewarm refused" in message
    assert "rollback failed: restoration refused" in message
