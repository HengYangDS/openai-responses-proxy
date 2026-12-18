"""Damaged lifecycle state is one classified InstallError or an invalid state, never a traceback."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zlib
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.cli import application
from openai_responses_proxy.lifecycle import artifact
from openai_responses_proxy.lifecycle import candidate
from openai_responses_proxy.lifecycle import command
from openai_responses_proxy.lifecycle import control
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import projection
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.deployment import apply
from openai_responses_proxy.lifecycle.deployment import handoff
from openai_responses_proxy.lifecycle.supervision import linux
from openai_responses_proxy.lifecycle.supervision import macos
from openai_responses_proxy.lifecycle.supervision import process
from openai_responses_proxy.lifecycle.transaction import completion
from openai_responses_proxy.serving import digest as payload_digest
from openai_responses_proxy.serving import identity
from tests.lifecycle.deployment.installation.fixtures import FakeServiceAdapter
from tests.lifecycle.deployment.installation.fixtures import FakeTransaction
from tests.lifecycle.deployment.installation.fixtures import as_transaction
from tests.lifecycle.fixtures import FIXTURE_GENERATION
from tests.lifecycle.fixtures import control_root
from tests.lifecycle.fixtures import install_context
from tests.lifecycle.fixtures import install_payload
from tests.lifecycle.fixtures import platform_context
from tests.lifecycle.fixtures import released_artifact
from tests.lifecycle.supervision.fixtures import completed as _completed
from tests.lifecycle.supervision.fixtures import temporary_context as _temporary_context
from tests.lifecycle.supervision.macos.fixtures import service as _service
from tests.lifecycle.test_artifact import _write_asset_set
from tests.serving.handoff.fixtures import idle_runtime

if TYPE_CHECKING:
    from collections.abc import Callable

    from pytest_mock import MockerFixture

    from openai_responses_proxy.lifecycle import context as runtime_context


def _canonical_journal(ctx: runtime_context.InstallationContext, **changes: object) -> None:
    """Write one canonical schema-7 journal whose fields a test damages."""
    root = Path(records.transaction_root(ctx))
    root.mkdir(parents=True, exist_ok=True)
    journal: dict[str, object] = {
        "schema_version": records.TRANSACTION_JOURNAL_SCHEMA,
        "state": "prepared",
        "transaction_id": FIXTURE_GENERATION,
        "version": "1.2.3",
        "receipt_sha256": "0" * 64,
        "fresh": False,
        "files": {"bin/run": "1" * 64},
    }
    journal.update(changes)
    Path(records.journal_path(ctx)).write_bytes(payload_digest.canonical_json(journal))


def test_status_and_doctor_classify_a_corrupt_selector_as_invalid(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path)
    install_root = Path(ctx.install_dir)
    install_root.mkdir(parents=True)
    generation.selector_path(ctx).write_text("not-json", encoding="utf-8")
    mocker.patch.object(control, "adapter").return_value.status.return_value = "absent"
    mocker.patch.object(control, "read_runtime", return_value=None)

    result = control.status(ctx)

    assert result["state"] == "invalid"
    assert "selector" in str(result["detail"])
    report = application._doctor(result)
    assert report["state"] == "invalid"
    assert report["next"] != "openai-responses-proxy doctor"


def test_installed_names_rejects_a_corrupt_selector_without_raising(
    tmp_path: Path,
) -> None:
    ctx = control_root(tmp_path)
    Path(ctx.install_dir).mkdir(parents=True)
    generation.selector_path(ctx).write_text("not-json", encoding="utf-8")
    installed = {
        "version": "1.2.3",
        "receipt_sha256": "0" * 64,
        "command": ctx.command,
        "transaction_id": FIXTURE_GENERATION,
    }
    committed = identity.LoadedPayloadIdentity(
        release="1.2.3",
        serving_payload_sha256="1" * 64,
        release_receipt_sha256="0" * 64,
        manifest_sha256="2" * 64,
        root=Path("/unused"),
    )

    assert control.installed_names(ctx, installed, committed) is False


@pytest.mark.parametrize(
    "damage",
    [{"state": ["prepared"]}, {"phase": ["materialized"]}],
    ids=("state-array", "phase-array"),
)
def test_journal_with_nonstring_state_or_phase_is_one_install_error(
    tmp_path: Path, damage: dict[str, object]
) -> None:
    ctx = control_root(tmp_path)
    _canonical_journal(ctx, **damage)

    with pytest.raises(errors.InstallError, match="journal"):
        records.read_journal(ctx)


def test_non_utf8_manifest_is_an_unavailable_manifest(tmp_path: Path) -> None:
    ctx = install_context(tmp_path)
    manifest = projection.payload_manifest_path(ctx)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_bytes(b"\xff\xfe")

    ok, detail = projection.verify_payload_manifest(ctx)

    assert ok is False
    assert "manifest" in detail


def test_canonical_relative_rejects_an_embedded_nul() -> None:
    with pytest.raises(errors.InstallError, match="canonical"):
        owned_files.canonical_relative("bin/a\x00b", "owned file")


def test_stale_temporary_out_of_range_pid_and_vanished_entry_are_foreign(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    huge = tmp_path / f".run.tmp-{'9' * 40}-{'a' * 32}"
    huge.write_text("residue", encoding="utf-8")
    assert owned_files.stale_temporary_target(huge) is None

    vanished = tmp_path / f".run.tmp-{1}-{'b' * 32}"
    vanished.write_text("residue", encoding="utf-8")
    mocker.patch.object(Path, "lstat", side_effect=FileNotFoundError)
    assert owned_files.stale_temporary_target(vanished) is None


def test_write_bytes_converts_a_failed_root_directory_creation(tmp_path: Path) -> None:
    blocked = tmp_path / "blocked"
    blocked.write_text("a file, not a directory", encoding="utf-8")

    with pytest.raises(errors.InstallError, match=r"could not be written|root"):
        owned_files.write_bytes(blocked / "bin" / "run", b"content", root=blocked)


def test_purge_converts_a_failed_digest_read(tmp_path: Path, *, mocker: MockerFixture) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    files = projection.owned_payload_files(ctx)
    mocker.patch.object(projection.digest, "sha256_file", side_effect=OSError("denied"))

    with pytest.raises(errors.InstallError, match="purge"):
        projection.purge_owned_files(Path(ctx.payload_dir), files)


def test_project_preserves_the_previous_link_when_the_destination_is_foreign(
    tmp_path: Path,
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
    command_path.write_text("foreign", encoding="utf-8")

    with pytest.raises(errors.InstallError, match="another owner"):
        command.project(command_path, new_target, previous=previous)

    assert previous_path.is_symlink()
    assert previous_path.resolve() == old_target.resolve()


def test_project_converts_a_failed_parent_directory_creation(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    target = tmp_path / "payload" / command.COMMAND_NAME
    target.parent.mkdir(parents=True)
    target.write_text("runtime", encoding="utf-8")
    command_path = tmp_path / "commands" / command.COMMAND_NAME
    mocker.patch.object(Path, "mkdir", side_effect=PermissionError("denied"))

    with pytest.raises(errors.InstallError, match="projection"):
        command.project(command_path, target)


def test_restore_converts_a_failed_unlink(tmp_path: Path, *, mocker: MockerFixture) -> None:
    target = tmp_path / "payload" / command.COMMAND_NAME
    target.parent.mkdir(parents=True)
    target.write_text("runtime", encoding="utf-8")
    command_path = tmp_path / "commands" / command.COMMAND_NAME
    command.project(command_path, target)
    previous = command.snapshot(tmp_path / "absent" / command.COMMAND_NAME, target)
    real_unlink = Path.unlink

    def fail_owned_unlink(self: Path, *, missing_ok: bool = False) -> None:
        if self == command_path:
            raise OSError("busy")
        real_unlink(self, missing_ok=missing_ok)

    mocker.patch.object(Path, "unlink", fail_owned_unlink)
    with pytest.raises(errors.InstallError, match=r"restoration|removal"):
        command.restore(command_path, target, previous)


def test_handoff_metadata_reports_non_utf8_manifest_as_install_error(
    tmp_path: Path,
) -> None:
    root = tmp_path / "payload"
    root.mkdir()
    (root / "payload-manifest.json").write_bytes(b"\xff\xfe")

    with pytest.raises(errors.InstallError, match="unavailable"):
        handoff.expected_metadata(str(root))


def test_purged_release_reports_a_manifest_missing_its_release_key(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, mocker=mocker)
    records.installed_path(ctx).unlink()
    manifest_path = projection.payload_manifest_path(ctx)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.pop("release")
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(errors.InstallError, match="manifest"):
        completion._purged_release(ctx)


def test_candidate_write_back_and_prewarm_failures_name_their_step(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    blob = released_artifact().peek_blobs()
    mocker.patch.object(candidate.digest, "sha256_file", side_effect=OSError("denied"))
    with pytest.raises(errors.InstallError, match="digest"):
        candidate.write_projection(ctx, blob, "1.2.3", {}, "0" * 64)
    mocker.stopall()

    mocker.patch.object(
        candidate.subprocess,
        "run",
        return_value=subprocess.CompletedProcess([], 3, stdout=b"", stderr=b"boom detail"),
    )
    with pytest.raises(errors.InstallError, match="exit 3") as raised:
        candidate.prewarm(ctx)
    assert "boom detail" not in str(raised.value)


def test_archive_blobs_converts_a_zlib_failure(tmp_path: Path, *, mocker: MockerFixture) -> None:
    paths = _write_asset_set(tmp_path)
    document = json.loads(paths["manifest"].read_bytes())
    mocker.patch.object(artifact.tarfile, "open", side_effect=zlib.error("corrupt"))

    with pytest.raises(errors.InstallError, match="malformed"):
        artifact._archive_blobs(paths["archive"].read_bytes(), document)


def test_trust_anchor_digest_binds_the_bytes_the_verifier_read(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    paths = _write_asset_set(tmp_path)
    original = paths["anchor"].read_bytes()

    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        del kwargs
        if "-f" in args:
            signed_file = Path(args[args.index("-f") + 1])
            assert signed_file.read_bytes() == original
        if "find-principals" in args:
            paths["anchor"].write_bytes(b"replaced after verification\n")
            return subprocess.CompletedProcess(
                args, 0, stdout=b"release@example.test\n", stderr=b""
            )
        return subprocess.CompletedProcess(args, 0, stdout=b"", stderr=b"")

    mocker.patch.object(artifact.subprocess, "run", side_effect=run)

    admitted = artifact.admit(paths["archive"], trust_anchor=paths["anchor"])
    receipt = admitted.receipt
    assert receipt["trust_anchor_sha256"] == hashlib.sha256(original).hexdigest()


def _released_deployment(
    tmp_path: Path, mocker: MockerFixture
) -> tuple[runtime_context.RuntimeContext, dict[str, object]]:
    """Admit one isolated installation whose listener serves the selected generation."""
    ctx = install_context(tmp_path)
    mocker.patch.object(generation, "selected_context", return_value=ctx)
    mocker.patch.object(
        process,
        "capture_executable",
        return_value=process.OwnedProcess(111, ctx.executable, 1.0),
    )
    mocker.patch.object(process, "listener_pids", return_value=[111])
    mocker.patch.object(process, "owned_process_alive", return_value=True)
    mocker.patch.object(process, "verified_proxy_listener_pids", return_value=[111])
    current = idle_runtime(
        pid=111,
        release="1.2.2",
        serving_payload_sha256="1" * 64,
        payload_manifest_sha256="2" * 64,
        release_receipt_sha256="3" * 64,
    )
    return ctx, current


def _deploy(
    ctx: runtime_context.RuntimeContext,
    payload: FakeTransaction,
    current: dict[str, object],
    mocker: MockerFixture,
) -> dict[str, object]:
    mocker.patch.object(generation, "control_context", side_effect=[ctx, payload.context])
    return apply.install(
        ctx,
        as_transaction(payload),
        adapter=FakeServiceAdapter(mocker=mocker),
        runtime_reader=lambda _ctx: current,
        timeout_seconds=30,
    )


def test_a_failing_recovery_preservation_keeps_the_unknown_outcome(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(
        apply,
        "request_handoff",
        side_effect=apply.UnknownDeploymentOutcome("outcome unknown"),
    )
    mocker.patch.object(
        payload,
        "preserve_for_recovery",
        side_effect=errors.InstallError("preserve failed"),
    )

    with pytest.raises(apply.UnknownDeploymentOutcome) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "outcome unknown" in str(raised.value)
    assert "preserve failed" in str(raised.value)


def test_a_failing_rollback_keeps_the_upgrade_failure(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx, current = _released_deployment(tmp_path, mocker)
    payload = FakeTransaction(ctx)
    mocker.patch.object(
        apply,
        "request_handoff",
        side_effect=apply.handoff.HandoffRefusedError("handoff control returned HTTP 503"),
    )
    mocker.patch.object(payload, "rollback", side_effect=errors.InstallError("rollback failed"))

    with pytest.raises(errors.InstallError) as raised:
        _deploy(ctx, payload, current, mocker)
    assert "returned HTTP 503" in str(raised.value)
    assert "rollback failed" in str(raised.value)


def _checked_run(
    responses: list[subprocess.CompletedProcess[str | bytes]],
) -> Callable[..., subprocess.CompletedProcess[str | bytes]]:
    """Simulate subprocess.run's check=True for a queued set of results."""
    remaining = list(responses)

    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str | bytes]:
        result = remaining.pop(0)
        if kwargs.get("check") and result.returncode:
            raise subprocess.CalledProcessError(result.returncode, args)
        return result

    return run


def test_linux_daemon_reload_failure_is_one_install_error(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = platform_context()
    ctx.user_home = str(tmp_path)
    mocker.patch.object(
        linux.subprocess,
        "run",
        side_effect=_checked_run([_completed(returncode=1)]),
    )

    with pytest.raises(errors.InstallError, match="daemon-reload"):
        linux._install_systemd(ctx, "/usr/bin/systemctl")


def test_macos_plutil_lint_failure_is_one_install_error(*, mocker: MockerFixture) -> None:
    with _temporary_context("log_dir") as ctx:
        plist = macos._plist_path(ctx)
        mocker.patch.object(macos.os, "getuid", return_value=501)
        mocker.patch.object(macos, "_domains", return_value=("user/501",))
        mocker.patch.object(macos, "_native_tool", side_effect=lambda name: name)
        Path(plist).parent.mkdir(parents=True, exist_ok=True)
        Path(plist).write_text(macos.render_plist(ctx), encoding="utf-8")
        predecessor = macos.process.OwnedProcess(41, ctx.executable, 1.0)
        successor = macos.process.OwnedProcess(73, ctx.executable, 2.0)
        mocker.patch.object(
            macos.process, "capture_executable", side_effect=[predecessor, successor]
        )
        mocker.patch.object(macos.process, "wait_for_exit", return_value=True)
        mocker.patch.object(macos.process, "owned_process_alive", return_value=True)
        mocker.patch.object(
            macos.subprocess,
            "run",
            side_effect=_checked_run(
                [
                    _completed(stdout=_service(41)),
                    _completed(),
                    _completed(returncode=113),
                    _completed(returncode=1),
                ]
            ),
        )

        with pytest.raises(errors.InstallError, match="plutil"):
            macos.install(ctx)


def test_macos_carrier_with_truncated_plist_is_one_install_error(
    tmp_path: Path,
) -> None:
    ctx = platform_context()
    ctx.user_home = str(tmp_path)
    plist = Path(macos._plist_path(ctx))
    plist.parent.mkdir(parents=True, exist_ok=True)
    plist.write_bytes(b"<plist><dict><key>")

    with pytest.raises(errors.InstallError, match="carrier is invalid"):
        macos._carrier(ctx)
