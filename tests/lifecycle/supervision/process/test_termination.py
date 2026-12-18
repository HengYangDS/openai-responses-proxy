"""Bounded generation-aware termination and exit evidence."""

from __future__ import annotations

import os
from dataclasses import astuple
from typing import TYPE_CHECKING
from typing import Literal

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle.supervision import process
from tests.lifecycle.supervision.fixtures import capture_generation

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestTermination:
    @pytest.mark.parametrize(
        ("phase", "failure", "reason"),
        [
            ("capture", process.psutil.AccessDenied(123), "access denied"),
            ("generation", TypeError("private observation"), "invalid native observation"),
            ("status", process.psutil.AccessDenied(123), "access denied"),
            ("signal", PermissionError(5, "private path and token"), "OS error 5"),
            ("wait", process.psutil.AccessDenied(123), "access denied"),
        ],
    )
    def test_unproved_termination_preserves_safe_failure_phase(
        self,
        phase: Literal["capture", "generation", "status", "signal", "wait"],
        failure: Exception,
        reason: Literal["access denied", "invalid native observation", "OS error 5"],
        *,
        mocker: MockerFixture,
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        constructor = mocker.patch.object(process.psutil, "Process", return_value=candidate)
        if phase == "capture":
            constructor.side_effect = failure
        else:
            operation = {
                "generation": candidate.create_time,
                "status": candidate.status,
                "signal": candidate.terminate,
                "wait": candidate.wait,
            }[phase]
            operation.side_effect = failure

        with pytest.raises(errors.InstallError, match=phase) as raised:
            process.terminate_owned_process(
                process.OwnedProcess(123, "/private/installed/proxy", 42.0),
                timeout_seconds=1.0,
            )

        assert reason in str(raised.value)
        assert "private" not in str(raised.value)
        if phase in {"capture", "generation", "status"}:
            candidate.terminate.assert_not_called()

    def test_timeout_is_unproved_exit_not_a_claim_of_a_survivor(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.wait.side_effect = process.psutil.TimeoutExpired(1, 123)
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        with pytest.raises(errors.InstallError, match=r"wait.*deadline expired") as raised:
            process.terminate_owned_process(
                process.OwnedProcess(123, "/private/installed/proxy", 42.0),
                timeout_seconds=1.0,
            )

        assert "exit is unproved" in str(raised.value)
        assert "still alive" not in str(raised.value)
        candidate.wait.assert_called_once_with(timeout=1.0)

    def test_captured_native_identity_survives_later_argv_denial(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.pid = 123
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.cmdline.side_effect = [
            ["/installed/openai-responses-proxy", "--internal-handoff-child"],
            process.psutil.AccessDenied(123),
        ]
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        owned = process.capture_executable(
            123,
            "/installed/openai-responses-proxy",
            roles={"--internal-handoff-child"},
        )

        assert owned is not None
        assert astuple(owned) == (
            123,
            os.path.realpath("/installed/openai-responses-proxy"),
            42.0,
        )
        assert process.terminate_owned_process(owned, timeout_seconds=1.0)
        candidate.terminate.assert_called_once_with()
        candidate.wait.assert_called_once_with(timeout=1.0)

    def test_protocol_proven_pid_capture_does_not_depend_on_native_argv(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.cmdline.side_effect = process.psutil.AccessDenied(123)
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        owned = capture_generation(123, "/installed/openai-responses-proxy")

        assert owned is not None
        assert astuple(owned) == (
            123,
            os.path.realpath("/installed/openai-responses-proxy"),
            42.0,
        )

    def test_captured_native_identity_failure_edges_are_portable(
        self, *, mocker: MockerFixture
    ) -> None:
        denied = mocker.Mock()
        denied.cmdline.return_value = ["/foreign/proxy", "--internal-handoff-child"]
        exited = mocker.Mock()
        exited.create_time.side_effect = process.psutil.NoSuchProcess(123)
        empty = mocker.Mock(pid=7)
        empty.cmdline.return_value = []
        inaccessible = mocker.Mock(pid=8)
        inaccessible.cmdline.side_effect = process.psutil.AccessDenied(8)

        constructor = mocker.patch.object(
            process.psutil,
            "Process",
            side_effect=[denied, exited],
        )
        assert (
            process.capture_executable(
                123,
                "/installed/openai-responses-proxy",
                roles={"--internal-handoff-child"},
            )
            is None
        )
        assert process.terminate_owned_process(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        )
        assert constructor.call_count == 2

        mocker.patch.object(process.psutil, "process_iter", return_value=[empty, inaccessible])
        assert process._process_inventory() == []

    def test_captured_native_identity_rejects_pid_reuse(self, *, mocker: MockerFixture) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 43.0
        mocker.patch.object(process.psutil, "Process", return_value=candidate)
        owned = process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)

        with pytest.raises(errors.InstallError, match="generation: captured identity changed"):
            process.terminate_owned_process(owned, timeout_seconds=1.0)
        candidate.terminate.assert_not_called()

    def test_captured_native_identity_observation_is_fail_closed(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        owned = process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        for case, failure in (
            ("capture", process.psutil.AccessDenied(123)),
            ("alive", process.psutil.AccessDenied(123)),
            ("terminate", process.psutil.TimeoutExpired(123, 1)),
        ):
            with subtests.test(case=case):
                candidate = mocker.Mock()
                candidate.cmdline.return_value = [
                    "/installed/openai-responses-proxy",
                    "--internal-handoff-child",
                ]
                candidate.create_time.return_value = 42.0
                candidate.status.return_value = process.psutil.STATUS_RUNNING
                if case == "terminate":
                    candidate.wait.side_effect = failure
                constructor = (
                    mocker.patch.object(process.psutil, "Process", return_value=candidate)
                    if case == "terminate"
                    else mocker.patch.object(process.psutil, "Process", side_effect=failure)
                )

                if case == "capture":
                    assert (
                        process.capture_executable(123, "/installed/openai-responses-proxy") is None
                    )
                elif case == "alive":
                    with pytest.raises(errors.InstallError, match="exit is unproved"):
                        process.owned_process_alive(owned)
                else:
                    with pytest.raises(errors.InstallError, match="wait: deadline expired"):
                        process.terminate_owned_process(owned, timeout_seconds=1.0)
                    candidate.terminate.assert_called_once_with()
                constructor.assert_called_once_with(123)
                mocker.stopall()

    def test_captured_native_identity_reports_the_same_running_generation(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.is_running.return_value = True
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.owned_process_alive(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        )

    def test_a_live_process_with_another_start_time_is_not_the_captured_generation(
        self,
    ) -> None:
        # The test's own process runs throughout: only the captured creation time differs.
        running = capture_generation(os.getpid(), "/installed/openai-responses-proxy")
        assert running is not None
        assert process.owned_process_alive(running)

        for offset in (-1.0, 1.0):
            reused = process.OwnedProcess(
                running.pid, running.executable, running.created_at + offset
            )
            assert not process.owned_process_alive(reused)

    def test_captured_native_identity_treats_a_zombie_as_exited(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_ZOMBIE
        candidate.is_running.return_value = True
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert not process.owned_process_alive(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        )

    def test_bounded_termination_accepts_an_adopted_zombie_tombstone(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.side_effect = [
            process.psutil.STATUS_RUNNING,
            process.psutil.STATUS_ZOMBIE,
        ]
        candidate.wait.side_effect = process.psutil.TimeoutExpired(123, 1)
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.terminate_owned_process(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0),
            timeout_seconds=1.0,
        )
        candidate.terminate.assert_called_once_with()

    def test_bounded_termination_accepts_an_already_zombie_generation(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_ZOMBIE
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.terminate_owned_process(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        )
        candidate.terminate.assert_not_called()

    def test_bounded_termination_observes_disappearance_after_timeout(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.side_effect = [42.0, process.psutil.NoSuchProcess(123)]
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.wait.side_effect = process.psutil.TimeoutExpired(123, 1)
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.terminate_owned_process(
            process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0),
            timeout_seconds=1.0,
        )

    def test_bounded_termination_fails_closed_when_timeout_state_is_unreadable(
        self, *, mocker: MockerFixture
    ) -> None:
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.side_effect = [
            process.psutil.STATUS_RUNNING,
            process.psutil.AccessDenied(123),
        ]
        candidate.wait.side_effect = process.psutil.TimeoutExpired(123, 1)
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        with pytest.raises(errors.InstallError, match="timeout observation: access denied"):
            process.terminate_owned_process(
                process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0),
                timeout_seconds=1.0,
            )

    def test_native_termination_rechecks_identity_and_waits(self, *, mocker: MockerFixture) -> None:
        roles = {"--internal-listener"}
        candidate = mocker.Mock()
        candidate.cmdline.return_value = [
            "/installed/openai-responses-proxy",
            "--internal-listener",
        ]
        constructor = mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.terminate_executable(
            123,
            "/installed/openai-responses-proxy",
            roles=roles,
            timeout_seconds=1.0,
        )
        constructor.assert_called_once_with(123)
        candidate.terminate.assert_called_once_with()
        candidate.wait.assert_called_once_with(timeout=1.0)

    def test_native_termination_accepts_already_exited_identity(
        self, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(
            process.psutil,
            "Process",
            side_effect=process.psutil.NoSuchProcess(123),
        )
        assert process.terminate_executable(123, "/installed/openai-responses-proxy")

    def test_native_termination_fails_closed(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        for case, identity, failure, expected in (
            (
                "another program",
                ["/usr/bin/other", "--internal-listener"],
                None,
                "other program",
            ),
            ("constructor", None, process.psutil.AccessDenied(123), "capture: access denied"),
            ("argv", ["raise-argv"], process.psutil.AccessDenied(123), "capture: access denied"),
            (
                "wait",
                ["/installed/openai-responses-proxy"],
                process.psutil.TimeoutExpired(123, 1),
                "wait: deadline expired",
            ),
        ):
            with subtests.test(case=case):
                candidate = mocker.Mock()
                candidate.cmdline.side_effect = failure if case == "argv" else [identity]
                candidate.wait.side_effect = failure if case == "wait" else None
                candidate.exe.return_value = "/usr/bin/other"
                constructor = mocker.patch.object(
                    process.psutil,
                    "Process",
                    side_effect=failure if case == "constructor" else [candidate],
                )
                if case == "another program":
                    assert not process.terminate_executable(
                        123, "/installed/openai-responses-proxy", timeout_seconds=1.0
                    )
                    constructor.assert_called_once_with(123)
                else:
                    with pytest.raises(errors.InstallError, match=expected):
                        process.terminate_executable(
                            123, "/installed/openai-responses-proxy", timeout_seconds=1.0
                        )
                if case != "wait":
                    candidate.terminate.assert_not_called()
                mocker.stopall()

    def test_native_termination_accepts_a_retired_launcher_kernel_identity(
        self, *, mocker: MockerFixture
    ) -> None:
        expected = os.path.abspath("/installed/openai-responses-proxy")
        candidate = mocker.Mock()
        candidate.cmdline.return_value = [
            "/installed/.retired-launcher",
            "--internal-listener",
        ]
        candidate.exe.return_value = expected
        mocker.patch.object(process.psutil, "Process", return_value=candidate)

        assert process.terminate_executable(
            123, expected, roles={"--internal-listener"}, timeout_seconds=1.0
        )
        candidate.terminate.assert_called_once_with()
        candidate.wait.assert_called_once_with(timeout=1.0)

    def test_empty_argv_is_proved_exited_or_refused_never_signalled(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        for status, running, expected, case in (
            (process.psutil.STATUS_ZOMBIE, True, True, "zombie"),
            (process.psutil.STATUS_RUNNING, False, True, "not running"),
            (process.psutil.STATUS_RUNNING, True, False, "running without argv"),
            (process.psutil.AccessDenied(123), True, None, "unreadable status"),
        ):
            with subtests.test(case=case):
                candidate = mocker.Mock()
                candidate.cmdline.return_value = []
                candidate.status.return_value = status if case != "unreadable status" else None
                if case == "unreadable status":
                    candidate.status.side_effect = status
                candidate.is_running.return_value = running
                mocker.patch.object(process.psutil, "Process", return_value=candidate)
                if expected is None:
                    with pytest.raises(errors.InstallError, match="capture: access denied"):
                        process.terminate_executable(123, "/installed/openai-responses-proxy")
                else:
                    assert (
                        process.terminate_executable(123, "/installed/openai-responses-proxy")
                        is expected
                    )
                candidate.terminate.assert_not_called()
                mocker.stopall()


class TestExitProof:
    def test_proven_exit_cases(self, *, mocker: MockerFixture) -> None:
        owned = process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        mocker.patch.object(
            process.psutil, "Process", side_effect=process.psutil.NoSuchProcess(123)
        )
        assert process.owned_process_exited(owned)

        for created, status, running in (
            (43.0, process.psutil.STATUS_RUNNING, True),
            (42.0, process.psutil.STATUS_ZOMBIE, True),
            (42.0, process.psutil.STATUS_RUNNING, False),
        ):
            candidate = mocker.Mock()
            candidate.create_time.return_value = created
            candidate.status.return_value = status
            candidate.is_running.return_value = running
            mocker.patch.object(process.psutil, "Process", return_value=candidate)
            assert process.owned_process_exited(owned)

        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.is_running.return_value = True
        mocker.patch.object(process.psutil, "Process", return_value=candidate)
        assert not process.owned_process_exited(owned)
        assert process.owned_process_alive(owned)

    def test_unproved_exit_raises_and_wait_refuses(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        owned = process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        for case, failure in (
            ("access denied", process.psutil.AccessDenied(123)),
            ("os error", OSError(5, "private")),
            ("non-finite", float("nan")),
        ):
            with subtests.test(case=case):
                candidate = mocker.Mock()
                candidate.create_time.return_value = failure
                mocker.patch.object(process.psutil, "Process", return_value=candidate)
                with pytest.raises(errors.InstallError, match="exit is unproved"):
                    process.owned_process_exited(owned)
                with pytest.raises(errors.InstallError, match="exit is unproved"):
                    process.wait_for_exit(owned, timeout_seconds=1.0)
                mocker.stopall()

        mocker.patch.object(process.psutil, "Process", side_effect=process.psutil.AccessDenied(123))
        with pytest.raises(errors.InstallError, match="exit is unproved: access denied"):
            process.owned_process_exited(owned)

    def test_wait_for_exit_returns_false_only_on_deadline(self, *, mocker: MockerFixture) -> None:
        owned = process.OwnedProcess(123, "/installed/openai-responses-proxy", 42.0)
        candidate = mocker.Mock()
        candidate.create_time.return_value = 42.0
        candidate.status.return_value = process.psutil.STATUS_RUNNING
        candidate.is_running.return_value = True
        mocker.patch.object(process.psutil, "Process", return_value=candidate)
        mocker.patch.object(process.time, "monotonic", side_effect=[0.0, 2.0])
        assert not process.wait_for_exit(owned, timeout_seconds=1.0)
