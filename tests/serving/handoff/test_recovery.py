"""Recovery, bounded abort and telemetry contracts for the handoff driver."""

from __future__ import annotations

import io
import json
import threading
from typing import TYPE_CHECKING

import pytest

from tests.serving.handoff.fixtures import UNBOUNDED_ACCEPT
from tests.serving.handoff.fixtures import HandoffFixture
from tests.serving.handoff.fixtures import child_message
from tests.serving.handoff.fixtures import entrypoint_module
from tests.serving.handoff.fixtures import expected_metadata
from tests.serving.handoff.fixtures import fake_child
from tests.serving.handoff.fixtures import fake_server
from tests.serving.handoff.fixtures import handoff_module

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestHandoffRecovery(HandoffFixture):
    """A handoff session stays recoverable and its failures stay observable."""

    def test_unconfirmed_precommit_abort_stays_fail_closed_instead_of_returning_idle(
        self, *, mocker: MockerFixture
    ) -> None:
        server = fake_server(mocker=mocker)
        child = fake_child(mocker=mocker)
        expected = expected_metadata()
        child.recv_message.side_effect = TimeoutError("no ready message")
        child.terminate_bounded.return_value = False
        child.kill_bounded = mocker.Mock(return_value=False)
        mocker.patch.object(self.p, "spawn_child", return_value=child)
        with pytest.raises(self.p.HandoffError):
            self.p.prepare(
                server, expected, self.context, accepted_at=UNBOUNDED_ACCEPT, timeout_seconds=1
            )
        assert self.p._HANDOFF_SESSION["state"] == "aborting"

    def test_unconfirmed_abort_keeps_the_child_and_a_later_prepare_completes_it(
        self, *, mocker: MockerFixture
    ) -> None:
        server = fake_server(mocker=mocker)
        failed = fake_child(pid=1111, mocker=mocker)
        failed.recv_message.side_effect = TimeoutError("no ready message")
        failed.terminate_bounded.return_value = False
        failed.kill_bounded = mocker.Mock(return_value=False)
        expected = expected_metadata()
        mocker.patch.object(self.p, "spawn_child", return_value=failed)
        with pytest.raises(self.p.HandoffError):
            self.p.prepare(
                server, expected, self.context, accepted_at=UNBOUNDED_ACCEPT, timeout_seconds=1
            )
        assert self.p._HANDOFF_SESSION["state"] == "aborting"
        assert self.p._HANDOFF_SESSION["child"] is failed
        assert self.p._HANDOFF_SESSION["child_pid"] == failed.runtime_pid
        assert self.p._HANDOFF_SESSION["transaction_id"] == expected["transaction_id"]

        spawn = mocker.patch.object(self.p, "spawn_child")
        with pytest.raises(self.p.HandoffError, match="could not be confirmed exited"):
            self.p.prepare(
                server, expected, self.context, accepted_at=UNBOUNDED_ACCEPT, timeout_seconds=1
            )
        spawn.assert_not_called()
        assert self.p._HANDOFF_SESSION["state"] == "aborting"
        assert self.p._HANDOFF_SESSION["child"] is failed

        failed.terminate_bounded.return_value = True
        replacement = fake_child(pid=2222, mocker=mocker)
        replacement.recv_message.return_value = child_message("ready", replacement, expected)
        spawn = mocker.patch.object(self.p, "spawn_child", return_value=replacement)
        prepared = self.p.prepare(
            server, expected, self.context, accepted_at=UNBOUNDED_ACCEPT, timeout_seconds=1
        )
        assert prepared["child"] is replacement
        assert self.p._HANDOFF_SESSION["state"] == "ready"
        assert self.p._HANDOFF_SESSION["child"] is replacement
        assert self.p._HANDOFF_SESSION["child_pid"] == replacement.runtime_pid
        spawn.assert_called_once()

    def test_aborting_session_without_a_child_handle_is_refused_as_a_conflict(
        self, *, mocker: MockerFixture
    ) -> None:
        server = fake_server(mocker=mocker)
        self.p._HANDOFF_SESSION["state"] = "aborting"
        spawn = mocker.patch.object(self.p, "spawn_child")
        with pytest.raises(self.p.HandoffConflictError, match="already in progress"):
            self.p.prepare(server, expected_metadata(), self.context, accepted_at=UNBOUNDED_ACCEPT)
        spawn.assert_not_called()
        assert self.p._HANDOFF_SESSION["state"] == "aborting"

    def test_a_second_prepare_during_an_unconfirmed_abort_recovery_is_refused(
        self, *, mocker: MockerFixture
    ) -> None:
        server = fake_server(mocker=mocker)
        expected = expected_metadata()
        failed = fake_child(pid=1111, mocker=mocker)
        entered = threading.Event()
        release = threading.Event()

        def terminate(_timeout: float) -> bool:
            entered.set()
            assert release.wait(timeout=5)
            return True

        failed.terminate_bounded.side_effect = terminate
        self.p._HANDOFF_SESSION.update(
            state="aborting",
            child=failed,
            child_pid=failed.runtime_pid,
            transaction_id=expected["transaction_id"],
        )
        replacement = fake_child(pid=2222, mocker=mocker)
        replacement.recv_message.return_value = child_message("ready", replacement, expected)
        spawn = mocker.patch.object(self.p, "spawn_child", return_value=replacement)
        results: list[object] = []

        def first() -> None:
            try:
                results.append(
                    self.p.prepare(
                        server,
                        expected,
                        self.context,
                        accepted_at=UNBOUNDED_ACCEPT,
                        timeout_seconds=1,
                    )
                )
            except self.p.HandoffError as exc:
                results.append(exc)

        thread = threading.Thread(target=first)
        thread.start()
        assert entered.wait(timeout=5)
        try:
            with pytest.raises(self.p.HandoffConflictError, match="already in progress"):
                self.p.prepare(
                    server, expected, self.context, accepted_at=UNBOUNDED_ACCEPT, timeout_seconds=1
                )
        finally:
            release.set()
            thread.join(timeout=5)

        assert len(results) == 1
        assert isinstance(results[0], dict)
        assert self.p._HANDOFF_SESSION["state"] == "ready"
        assert self.p._HANDOFF_SESSION["child"] is replacement
        spawn.assert_called_once()

    def test_discard_preparation_aborts_the_child_and_resets_only_when_confirmed(
        self, *, mocker: MockerFixture
    ) -> None:
        child = fake_child(mocker=mocker)
        self.p._HANDOFF_SESSION.update(state="ready", transaction_id="txn-1", child_pid=999)
        child.terminate_bounded.return_value = False
        child.kill_bounded = mocker.Mock(return_value=False)
        with pytest.raises(self.p.HandoffError, match="could not be confirmed exited"):
            self.p.discard_preparation(child)
        assert self.p._HANDOFF_SESSION["state"] == "aborting"
        assert self.p._HANDOFF_SESSION["child"] is child

        child.terminate_bounded.return_value = True
        self.p.discard_preparation(child)
        assert self.p._HANDOFF_SESSION["state"] == "idle"
        assert self.p._HANDOFF_SESSION["transaction_id"] is None
        assert self.p._HANDOFF_SESSION["child_pid"] is None
        assert self.p._HANDOFF_SESSION.get("child") is None

    def test_outcome_wait_covers_the_commit_worst_case(self, *, mocker: MockerFixture) -> None:
        self.p._HANDOFF_SESSION.update(state="committing", outcome=None, timeout_seconds=0.1)
        event = self.p._HANDOFF_SESSION["outcome_ready"]
        assert isinstance(event, threading.Event)
        wait = mocker.patch.object(event, "wait", return_value=False)
        log = mocker.Mock()
        object.__setattr__(self.context, "log", log)

        outcome, _ = self.p._wait_for_handoff_outcome(self.context)

        assert outcome is None
        assert wait.call_args.kwargs["timeout"] >= (
            2 * 0.1 + 2 * self.p.HANDOFF_CHILD_EXIT_TIMEOUT_SECONDS
        )
        log.assert_called_once_with("event=handoff_outcome_missing state=committing")

    def test_outcome_wait_does_not_log_when_the_outcome_is_recorded(
        self, *, mocker: MockerFixture
    ) -> None:
        self.p._HANDOFF_SESSION.update(state="finalized", outcome="finalized", timeout_seconds=0.1)
        log = mocker.Mock()
        object.__setattr__(self.context, "log", log)

        outcome, _ = self.p._wait_for_handoff_outcome(self.context)

        assert outcome == "finalized"
        log.assert_not_called()

    def test_handoff_child_failure_logs_state_and_exception_class_and_exits_one(
        self, *, mocker: MockerFixture
    ) -> None:
        context = entrypoint_module._handoff_context()
        log = mocker.Mock()
        object.__setattr__(context, "log", log)
        prepare = {
            "type": "prepare",
            "protocol_version": handoff_module.HANDOFF_PROTOCOL_VERSION,
            "transaction_id": "txn-child",
            "release": context.release_version(),
            "serving_payload_sha256": context.serving_payload_sha256(),
            "release_receipt_sha256": context.release_receipt_sha256(),
            "manifest_sha256": context.payload_manifest_sha256(),
            "listener_fd": -1,
        }
        raw = json.dumps(prepare, separators=(",", ":")).encode() + b"\n"
        mocker.patch.object(self.p.sys, "stdin", mocker.Mock(buffer=io.BytesIO(raw)))
        mocker.patch.object(self.p.sys, "stdout", mocker.Mock(buffer=io.BytesIO()))
        self.p.reset_session_to_idle()

        assert self.p.run_child(context) == 1

        log.assert_called_once_with(
            "event=handoff_child_failed state=preparing exception=HandoffError"
        )
