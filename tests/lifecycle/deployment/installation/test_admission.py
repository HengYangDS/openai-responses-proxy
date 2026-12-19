"""Deployment identity admission and public failure boundaries."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import install
from openai_responses_proxy.lifecycle.deployment import apply
from openai_responses_proxy.lifecycle.supervision import process
from tests.lifecycle.deployment.installation.fixtures import FakeServiceAdapter
from tests.lifecycle.deployment.installation.fixtures import FakeTransaction
from tests.lifecycle.deployment.installation.fixtures import ReleasedDeploymentFixture
from tests.lifecycle.deployment.installation.fixtures import as_transaction
from tests.lifecycle.fixtures import control_root
from tests.serving.handoff.fixtures import idle_runtime

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


class TestReleasedDeployment(ReleasedDeploymentFixture):
    def test_upgrade_requires_the_control_supervisor_before_payload_mutation(
        self, *, mocker: MockerFixture
    ) -> None:
        payload = FakeTransaction(self.ctx)
        current = self.current_runtime()
        service = FakeServiceAdapter(configured="/retired/launcher", mocker=mocker)
        mocker.patch.object(process, "verified_proxy_listener_pids", return_value=[111])
        request = mocker.patch.object(apply, "request_handoff")

        with pytest.raises(errors.InstallError, match="lifecycle control executable"):
            self.deploy(payload, current, adapter=service, mocker=mocker)

        assert payload.events == []
        service.install_mock.assert_not_called()
        request.assert_not_called()

    def test_incompatible_or_unverified_runtime_refuses_before_write(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        for current, captured, message in (
            (
                dict[str, object](pid=111),
                mocker.sentinel.process,
                "incompatible",
            ),
            (
                self.current_runtime(
                    handoff_state="finalized",
                    handoff_transaction_id="txn-previous",
                    serving_payload_sha256=None,
                ),
                mocker.sentinel.process,
                "incompatible",
            ),
            (self.current_runtime(), None, "generation"),
            (self.current_runtime(pid=True), mocker.sentinel.process, "identity"),
        ):
            with subtests.test(message=message):
                payload = FakeTransaction(self.ctx)
                if captured is None:
                    mocker.patch.object(process, "capture_executable", return_value=None)
                with pytest.raises(errors.InstallError, match=message):
                    self.deploy(payload, current, mocker=mocker)
                assert payload.events == []

    def test_unidentified_listener_refuses_fresh_install_before_write(
        self, *, mocker: MockerFixture
    ) -> None:
        payload = FakeTransaction(self.ctx)
        mocker.patch.object(process, "listener_pids", return_value=[111])

        with pytest.raises(errors.InstallError, match="identity"):
            self.deploy(payload, None, mocker=mocker)

        assert payload.events == []

    @pytest.mark.parametrize(
        ("failure", "expected"),
        [
            (OSError(13, "private detail"), "operating-system operation failed (OS error 13)"),
            (OSError("private detail"), "operating-system operation failed"),
            (RuntimeError("private detail"), "operation failed"),
            (KeyboardInterrupt("private detail"), "operation failed"),
        ],
    )
    def test_public_failure_projection_does_not_expose_exception_types(
        self, failure: BaseException, expected: str
    ) -> None:
        assert errors.failure_summary(failure) == expected


def test_install_module_exposes_only_its_declared_surface() -> None:
    public = sorted(name for name in vars(install) if not name.startswith("_"))
    assert public == [
        "Path",
        "TYPE_CHECKING",
        "annotations",
        "apply",
        "artifact",
        "command",
        "config",
        "control",
        "errors",
        "generation",
        "identity",
        "install_asset",
        "native_service",
        "process",
        "records",
        "runtime_context",
        "runtime_spec",
        "transaction",
    ]


def test_install_admission_failure_closes_the_prepared_transaction(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path)
    payload = mocker.Mock()
    payload.rollback_if_prepared.return_value = True
    mocker.patch.object(install.artifact, "admit", return_value="released")
    mocker.patch.object(install.transaction, "begin_transaction", return_value=payload)
    mocker.patch.object(
        install.apply,
        "install",
        side_effect=errors.InstallError("installed runtime identity is not verified"),
    )

    with pytest.raises(errors.InstallError, match="identity is not verified"):
        install.install_asset(
            ctx,
            tmp_path / "release.tar.gz",
            trust_anchor=tmp_path / "allowed-signers",
        )

    payload.rollback_if_prepared.assert_called_once_with()


@pytest.mark.parametrize("unavailable", [False, True])
def test_install_admission_failure_retains_failed_prepared_cleanup(
    tmp_path: Path, *, unavailable: bool, mocker: MockerFixture
) -> None:
    ctx = control_root(tmp_path)
    payload = mocker.Mock()
    failure_type = errors.NativeServiceUnavailableError if unavailable else errors.InstallError
    initial = failure_type("initial installation boundary failed")
    payload.rollback_if_prepared.side_effect = errors.InstallError(
        "payload generation removal failed (OS error 32)"
    )
    mocker.patch.object(install.artifact, "admit", return_value="released")
    mocker.patch.object(install.transaction, "begin_transaction", return_value=payload)
    mocker.patch.object(install.apply, "install", side_effect=initial)

    with pytest.raises(failure_type) as raised:
        install.install_asset(
            ctx,
            tmp_path / "release.tar.gz",
            trust_anchor=tmp_path / "allowed-signers",
        )

    assert str(raised.value) == (
        "installation failed: initial installation boundary failed; "
        "prepared payload cleanup failed: payload generation removal failed (OS error 32)"
    )
    assert raised.value.code == initial.code
    assert raised.value.next_command == initial.next_command
    payload.rollback_if_prepared.assert_called_once_with()


def test_refused_rollback_reports_a_failed_cleanup_with_its_refusal(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    """A rollback names both failures when the transaction it opened cannot be closed."""
    payload = mocker.Mock()
    payload.rollback_if_prepared.side_effect = errors.InstallError(
        "payload generation removal failed (OS error 32)"
    )
    mocker.patch.object(apply.transaction, "begin_rollback_transaction", return_value=payload)
    mocker.patch.object(apply.generation, "selected_context", return_value=mocker.Mock())
    mocker.patch.object(apply.handoff, "capture_source_listener", return_value=mocker.Mock())
    mocker.patch.object(
        apply, "install", side_effect=errors.InstallError("installed runtime is incompatible")
    )

    with pytest.raises(errors.InstallError) as raised:
        apply.rollback(
            control_root(tmp_path),
            mocker.Mock(),
            adapter=FakeServiceAdapter(mocker=mocker),
            runtime_reader=lambda _ctx: idle_runtime(),
        )

    assert str(raised.value) == (
        "rollback failed: installed runtime is incompatible; "
        "prepared payload cleanup failed: payload generation removal failed (OS error 32)"
    )


def test_an_interrupted_transition_still_closes_its_prepared_transaction(
    *, mocker: MockerFixture
) -> None:
    """An interrupt before any projection closes the transaction and stays an interrupt."""
    payload = mocker.Mock()
    payload.rollback_if_prepared.return_value = True

    def interrupted() -> None:
        with apply.closing_prepared(payload, "installation"):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        interrupted()
    payload.rollback_if_prepared.assert_called_once_with()


def test_a_first_installation_refuses_a_listener_that_no_generation_can_own(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    """Nothing is selected, so whatever answers on the port is not this installation's.

    The refusal is that of a listener that fails its capture, and no process is looked at.
    """
    ctx = control_root(tmp_path)
    payload = FakeTransaction(ctx)
    service = FakeServiceAdapter(mocker=mocker)
    capture = mocker.spy(process, "capture_executable")
    current = ReleasedDeploymentFixture.current_runtime(pid=4242)

    with pytest.raises(errors.InstallError) as refused:
        apply.install(
            ctx, as_transaction(payload), adapter=service, runtime_reader=lambda _ctx: current
        )

    assert str(refused.value) == "installed listener process generation is not verified"
    assert payload.events == []
    capture.assert_not_called()
    service.install_mock.assert_not_called()
