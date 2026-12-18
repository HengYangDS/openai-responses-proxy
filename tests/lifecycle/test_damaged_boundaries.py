"""Projection, anchor and supervision boundaries convert failures to InstallError."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import artifact
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle.deployment import apply
from openai_responses_proxy.lifecycle.supervision import linux
from tests.lifecycle.deployment.installation.fixtures import FakeTransaction
from tests.lifecycle.fixtures import platform_context
from tests.lifecycle.test_damaged_state import _deploy
from tests.lifecycle.test_damaged_state import _released_deployment

if TYPE_CHECKING:
    import os

    from pytest_mock import MockerFixture


def test_restore_snapshot_with_a_file_parent_is_one_install_error(tmp_path: Path) -> None:
    target = tmp_path / "old" / command.COMMAND_NAME
    target.parent.mkdir(parents=True)
    target.write_text("old", encoding="utf-8")
    previous_path = tmp_path / "previous" / command.COMMAND_NAME
    previous_path.parent.mkdir(parents=True)
    previous_path.symlink_to(target)
    previous = command.snapshot(previous_path, target)
    blocked = tmp_path / "blocked"
    blocked.write_text("a file, not a directory", encoding="utf-8")
    command_path = blocked / command.COMMAND_NAME

    with pytest.raises(errors.InstallError, match="restoration"):
        command._restore_snapshot(command_path, target, previous)


def test_project_keeps_the_previous_link_when_parent_creation_fails(tmp_path: Path) -> None:
    old_target = tmp_path / "old" / command.COMMAND_NAME
    old_target.parent.mkdir(parents=True)
    old_target.write_text("old", encoding="utf-8")
    new_target = tmp_path / "new" / command.COMMAND_NAME
    new_target.parent.mkdir(parents=True)
    new_target.write_text("new", encoding="utf-8")
    previous_path = tmp_path / "previous" / command.COMMAND_NAME
    previous_path.parent.mkdir(parents=True)
    previous_path.symlink_to(old_target)
    previous = command.snapshot(previous_path, old_target)
    blocked = tmp_path / "blocked"
    blocked.write_text("a file, not a directory", encoding="utf-8")
    command_path = blocked / command.COMMAND_NAME

    with pytest.raises(errors.InstallError, match="projection"):
        command.project(command_path, new_target, previous=previous)

    assert previous_path.is_symlink()
    assert previous_path.resolve() == old_target.resolve()


def test_project_reports_projection_and_restoration_failures_together(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    old_target = tmp_path / "old" / command.COMMAND_NAME
    old_target.parent.mkdir(parents=True)
    old_target.write_text("old", encoding="utf-8")
    new_target = tmp_path / "new" / command.COMMAND_NAME
    new_target.parent.mkdir(parents=True)
    new_target.write_text("new", encoding="utf-8")
    previous_path = tmp_path / "previous" / command.COMMAND_NAME
    previous_path.parent.mkdir(parents=True)
    previous_path.symlink_to(old_target)
    previous = command.snapshot(previous_path, old_target)
    command_path = tmp_path / "commands" / command.COMMAND_NAME
    command_path.parent.mkdir(parents=True)
    mocker.patch.object(Path, "replace", side_effect=OSError("busy"))
    mocker.patch.object(
        command, "_restore_snapshot", side_effect=errors.InstallError("restoration failed")
    )

    with pytest.raises(errors.InstallError) as raised:
        command.project(command_path, new_target, previous=previous)
    assert "projection" in str(raised.value)
    assert "restoration failed" in str(raised.value)


def test_verify_signature_reports_a_failed_anchor_temporary(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    mocker.patch.object(Path, "write_bytes", side_effect=OSError(28, "No space left"))

    with pytest.raises(errors.InstallError, match="trust anchor"):
        artifact._verify_signature(b"content", tmp_path / "signature", tmp_path / "anchor", b"key")


def test_linux_unit_write_failure_is_one_install_error(tmp_path: Path) -> None:
    ctx = platform_context()
    ctx.user_home = str(tmp_path / "home")
    home = Path(ctx.user_home)
    home.mkdir(parents=True)
    (home / ".config").write_text("a file, not a directory", encoding="utf-8")

    with pytest.raises(errors.InstallError, match="unit"):
        linux._install_systemd(ctx, "/usr/bin/systemctl")


def test_real_parent_converts_an_unreadable_ancestor(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    root = tmp_path / "payload"
    root.mkdir()
    ancestor = root / "bin"
    real_lstat = Path.lstat

    def lstat(self: Path) -> os.stat_result:
        if self == ancestor:
            raise PermissionError(13, "denied")
        return real_lstat(self)

    mocker.patch.object(Path, "lstat", lstat)
    with pytest.raises(errors.InstallError, match="ancestor"):
        owned_files.write_bytes(ancestor / "run", b"content", root=root)


def test_successor_rebind_and_preservation_failures_report_both(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(apply, "request_handoff", return_value=current)
    mocker.patch.object(
        apply, "bind_control_supervisor", side_effect=errors.InstallError("rebind failed")
    )
    mocker.patch.object(
        payload, "preserve_for_recovery", side_effect=errors.InstallError("preserve failed")
    )

    with pytest.raises(apply.UnknownDeploymentOutcome) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "rebind failed" in str(raised.value)
    assert "preserve failed" in str(raised.value)


def test_proof_and_preservation_failures_report_both(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(
        apply, "request_handoff", side_effect=apply.handoff.HandoffRefusedError("handoff 503")
    )
    mocker.patch.object(
        apply, "_require_serving_predecessor", side_effect=errors.InstallError("proof failed")
    )
    mocker.patch.object(
        payload, "preserve_for_recovery", side_effect=errors.InstallError("preserve failed")
    )

    with pytest.raises(apply.UnknownDeploymentOutcome) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "proof failed" in str(raised.value)
    assert "preserve failed" in str(raised.value)


def test_unknown_outcome_preserve_raw_os_error_is_reported(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(
        apply, "request_handoff", side_effect=apply.UnknownDeploymentOutcome("outcome unknown")
    )
    mocker.patch.object(payload, "preserve_for_recovery", side_effect=OSError(28, "No space"))

    with pytest.raises(apply.UnknownDeploymentOutcome) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "outcome unknown" in str(raised.value)
    assert "operating-system" in str(raised.value)


def test_rollback_raw_os_error_keeps_the_upgrade_failure(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(
        apply, "request_handoff", side_effect=apply.handoff.HandoffRefusedError("handoff 503")
    )
    mocker.patch.object(payload, "rollback", side_effect=OSError(28, "No space"))

    with pytest.raises(errors.InstallError) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "handoff 503" in str(raised.value)
    assert "operating-system" in str(raised.value)


def test_rollback_dual_failure_preserves_the_original_error_class(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    refusal = apply.handoff.HandoffRefusedError("handoff 503")
    refusal.code = "custom_refusal"
    refusal.next_command = "openai-responses-proxy uninstall --purge"
    mocker.patch.object(apply, "request_handoff", side_effect=refusal)
    mocker.patch.object(payload, "rollback", side_effect=errors.InstallError("rollback failed"))

    with pytest.raises(apply.handoff.HandoffRefusedError) as raised:
        _deploy(ctx, payload, current, mocker)
    assert raised.value.code == "custom_refusal"
    assert raised.value.next_command == "openai-responses-proxy uninstall --purge"
    assert "handoff 503" in str(raised.value)
    assert "rollback failed" in str(raised.value)
