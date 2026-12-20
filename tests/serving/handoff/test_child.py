"""Rolling-handoff child contracts.

They cover launch arguments, the child, its listener and control framing.
"""

from __future__ import annotations

import io
import json
import os
import socket
import subprocess
import sys
from typing import TYPE_CHECKING
from typing import cast

import psutil
import pytest

from openai_responses_proxy.serving.handoff import protocol as handoff_protocol_module
from tests.serving.handoff.fixtures import entrypoint_module
from tests.serving.handoff.fixtures import expected_metadata
from tests.serving.handoff.fixtures import handoff_module

if TYPE_CHECKING:
    from collections.abc import Mapping

    from pytest_mock import MockerFixture
    from pytest_mock import MockType


def runtime_gone(pid: int) -> bool:
    try:
        return bool(psutil.Process(pid).status() == psutil.STATUS_ZOMBIE)
    except psutil.NoSuchProcess:
        return True


class TestHandoffChild:
    def setup_method(self) -> None:
        self.p = handoff_protocol_module

    def test_child_constructor_requires_both_control_pipes(self, *, mocker: MockerFixture) -> None:
        def reject_pipes(pipes: tuple[MockType | None, MockType | None]) -> None:
            process = mocker.Mock(stdin=pipes[0], stdout=pipes[1])
            with pytest.raises(self.p.HandoffError, match="pipes are unavailable"):
                self.p.HandoffChild(process)

        for pipes in ((None, mocker.Mock()), (mocker.Mock(), None)):
            reject_pipes(pipes)

        child = self.p.HandoffChild(mocker.Mock(stdin=io.BytesIO(), stdout=io.BytesIO()))
        with pytest.raises(self.p.HandoffError, match="runtime has not started"):
            _ = child.runtime_pid

    def test_child_message_writer_rejects_oversized_messages_and_broken_pipes(
        self, *, mocker: MockerFixture
    ) -> None:
        process = mocker.Mock(stdin=mocker.Mock(), stdout=mocker.Mock())
        child = self.p.HandoffChild(process)
        with pytest.raises(self.p.HandoffError, match="exceeds the control limit"):
            child.send_message({"value": "x" * self.p.HANDOFF_CONTROL_MAX_BYTES})
        process.stdin.write.side_effect = BrokenPipeError
        with pytest.raises(self.p.HandoffError, match="pipe write failed"):
            child.send_message({"type": "prepare"})

    def test_child_reader_projects_timeout_and_malformed_messages(
        self, *, mocker: MockerFixture
    ) -> None:
        def reject(case: tuple[bytes, str]) -> None:
            raw, message = case
            process = mocker.Mock(stdin=io.BytesIO(), stdout=io.BytesIO(raw))
            child = self.p.HandoffChild(process)
            with pytest.raises(self.p.HandoffError, match=message):
                child.recv_message(0.1)

        cases = (
            (b"", "control pipe closed"),
            (
                b"x" * (self.p.HANDOFF_CONTROL_MAX_BYTES + 1),
                "exceeds the control limit",
            ),
            (b"{\n", "invalid JSON"),
            (b"[]\n", "must be an object"),
        )
        for case in cases:
            reject(case)

        process = mocker.Mock(stdin=io.BytesIO(), stdout=mocker.Mock())
        child = self.p.HandoffChild(process)
        child._reader_started = True
        with pytest.raises(self.p.HandoffError, match="response timed out"):
            child.recv_message(0)

        child = self.p.HandoffChild(
            mocker.Mock(stdin=io.BytesIO(), stdout=io.BytesIO(b'{"type":"ready"}\n'))
        )
        assert child.recv_message(1) == {"type": "ready"}
        child._start_reader()
        assert child._reader_started

        broken = mocker.Mock()
        broken.readline.side_effect = OSError
        child = self.p.HandoffChild(mocker.Mock(stdin=io.BytesIO(), stdout=broken))
        with pytest.raises(self.p.HandoffError, match="pipe read failed"):
            child.recv_message(0.1)

        child = self.p.HandoffChild(
            mocker.Mock(
                stdin=io.BytesIO(),
                stdout=io.BytesIO(b'{"type":"started","pid":false}\n'),
            )
        )
        with pytest.raises(self.p.HandoffError, match="STARTED identity mismatch"):
            child.await_runtime(1)

    def test_bounded_child_shutdown_signals_the_group_and_requires_both_exits(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        killpg = mocker.patch.object(self.p.os, "killpg")
        cases = (
            # launcher already reaped, no runtime bound: no signal, confirmed
            (0, 0, None, True, False),
            # launcher unreaped and runtime gone: group signal, confirmed
            (None, 0, None, True, True),
            # launcher wait times out: unconfirmed
            (None, None, subprocess.TimeoutExpired("child", 0.01), False, True),
        )
        for method, sig in (
            ("terminate_bounded", self.p._signal_number("SIGTERM")),
            ("kill_bounded", self.p._signal_number("SIGKILL")),
        ):
            for returncode, poll_result, wait_effect, expected, signalled in cases:
                with subtests.test(method=method, returncode=returncode, poll=poll_result):
                    killpg.reset_mock()
                    process = mocker.Mock(pid=4242, stdin=mocker.Mock(), stdout=mocker.Mock())
                    process.returncode = returncode
                    process.poll.return_value = poll_result
                    process.wait.side_effect = wait_effect
                    assert getattr(self.p.HandoffChild(process), method)(0.01) is expected
                    if signalled:
                        killpg.assert_called_once_with(4242, sig)
                    else:
                        killpg.assert_not_called()

    def test_stop_is_unconfirmed_while_the_runtime_pid_lives(
        self, *, mocker: MockerFixture
    ) -> None:
        process = mocker.Mock(pid=4242, stdin=mocker.Mock(), stdout=mocker.Mock())
        process.returncode = None
        process.wait.return_value = 0
        process.poll.return_value = 0
        mocker.patch.object(self.p.os, "killpg")
        runtime = mocker.Mock()
        runtime.create_time.return_value = 10.0
        runtime.status.return_value = "sleeping"
        mocker.patch.object(self.p.psutil, "Process", return_value=runtime)
        child = self.p.HandoffChild(process)
        child._runtime_pid = 5150
        child._runtime_created_at = 10.0
        assert child.kill_bounded(0.05) is False

    def test_stop_is_confirmed_only_when_the_runtime_pid_is_gone_or_replaced(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        process = mocker.Mock(pid=4242, stdin=mocker.Mock(), stdout=mocker.Mock())
        process.returncode = None
        process.wait.return_value = 0
        process.poll.return_value = 0
        mocker.patch.object(self.p.os, "killpg")
        cases = (
            ("gone", self.p.psutil.NoSuchProcess(5150), None, None, True),
            ("replaced", None, 11.0, "sleeping", True),
            ("zombie", None, 10.0, self.p.psutil.STATUS_ZOMBIE, True),
            ("unobservable", OSError("denied"), None, None, False),
        )
        for name, raise_error, created, status, expected in cases:
            with subtests.test(case=name):
                runtime = mocker.Mock()
                runtime.create_time.return_value = created
                runtime.status.return_value = status
                if raise_error is not None:
                    mocker.patch.object(self.p.psutil, "Process", side_effect=raise_error)
                else:
                    mocker.patch.object(self.p.psutil, "Process", return_value=runtime)
                child = self.p.HandoffChild(process)
                child._runtime_pid = 5150
                child._runtime_created_at = 10.0
                assert child.kill_bounded(0.05) is expected

    def test_a_real_launcher_that_exits_while_its_runtime_lives_is_stopped_with_its_group(
        self,
    ) -> None:
        launcher = (
            "import json, subprocess, sys, time\n"
            "runtime = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
            "print(json.dumps({'type': 'started', 'pid': runtime.pid}), flush=True)\n"
            "time.sleep(0.2)\n"
        )
        process = subprocess.Popen(
            [sys.executable, "-c", launcher],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            start_new_session=True,
        )
        child = self.p.HandoffChild(process)
        runtime_pid = child.await_runtime(5)
        assert process.wait(timeout=5) == 0
        try:
            assert child.kill_bounded(5) is True
            assert runtime_gone(runtime_pid)
        finally:
            if not runtime_gone(runtime_pid):
                psutil.Process(runtime_pid).kill()
                psutil.Process(runtime_pid).wait(timeout=5)
            if process.stdin is not None:
                process.stdin.close()
            if process.stdout is not None:
                process.stdout.close()

    def test_spawn_inherits_only_the_listener_and_sends_its_descriptor(
        self, *, mocker: MockerFixture
    ) -> None:
        expected = expected_metadata(transaction_id="txn-platform", release_receipt_sha256="e" * 64)
        process = mocker.Mock(
            pid=4242,
            stdin=mocker.Mock(),
            stdout=io.BytesIO(json.dumps({"type": "started", "pid": 4242}).encode() + b"\n"),
        )
        listener = mocker.Mock()
        listener.fileno.return_value = 37
        popen = mocker.patch("subprocess.Popen", return_value=process)
        child = self.p.spawn_child(listener, expected, entrypoint_module._handoff_context())
        assert child.process is process
        args, kwargs = popen.call_args
        assert args[0] == [
            str(entrypoint_module._handoff_context().executable),
            "--internal-handoff-child",
        ]
        assert (
            kwargs["pass_fds"],
            kwargs["close_fds"],
            kwargs["stdin"],
            kwargs["stdout"],
            kwargs["start_new_session"],
        ) == ((37,), True, subprocess.PIPE, subprocess.PIPE, True)
        environment = kwargs["env"]
        assert "PYTHONPATH" not in environment
        assert environment["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
        assert environment[self.p.runtime_config.HOME_ENV] == str(
            entrypoint_module._handoff_context().executable.parent.parent
        )
        assert environment[self.p.runtime_config.STATE_HOME_ENV]
        written = b"".join(call.args[0] for call in process.stdin.write.call_args_list)
        assert json.loads(written.splitlines()[0])["listener_fd"] == 37

    def test_spawn_binds_protocol_identity_to_the_runtime_not_the_launcher(
        self, *, mocker: MockerFixture
    ) -> None:
        expected = expected_metadata(transaction_id="txn-runtime-pid")
        launcher_pid = 4242
        runtime_pid = 5150
        process = mocker.Mock(
            pid=launcher_pid,
            stdin=io.BytesIO(),
            stdout=io.BytesIO(json.dumps({"type": "started", "pid": runtime_pid}).encode() + b"\n"),
        )
        listener = mocker.Mock()
        listener.fileno.return_value = 37
        mocker.patch("subprocess.Popen", return_value=process)
        child = self.p.spawn_child(listener, expected, entrypoint_module._handoff_context())

        assert child.process.pid == launcher_pid
        assert child.runtime_pid == runtime_pid

    def test_spawn_write_failure_escalates_from_terminate_to_kill(
        self, *, mocker: MockerFixture
    ) -> None:
        fake_process = mocker.Mock(
            pid=4242,
            stdin=mocker.Mock(),
            stdout=io.BytesIO(b'{"type":"started","pid":4242}\n'),
        )
        listener = mocker.Mock()
        listener.fileno.return_value = 37
        mocker.patch("subprocess.Popen", return_value=fake_process)
        mocker.patch.object(self.p.HandoffChild, "send_message", side_effect=BrokenPipeError)
        terminate = mocker.patch.object(
            self.p.HandoffChild, "terminate_bounded", return_value=False
        )
        kill = mocker.patch.object(self.p.HandoffChild, "kill_bounded", return_value=True)
        with pytest.raises(BrokenPipeError):
            self.p.spawn_child(
                listener,
                expected_metadata(transaction_id="txn-platform", release_receipt_sha256="e" * 64),
                entrypoint_module._handoff_context(),
            )
        terminate.assert_called_once()
        kill.assert_called_once()

    def test_listener_reconstruction_uses_the_inherited_descriptor(
        self, *, mocker: MockerFixture
    ) -> None:
        fake_socket = mocker.Mock()
        ctor = mocker.patch.object(socket, "socket", return_value=fake_socket)
        assert self.p.listener_from_prepare({"listener_fd": 37}) is fake_socket
        ctor.assert_called_once_with(fileno=37)

    def test_listener_reconstruction_rejects_an_invalid_descriptor(self) -> None:
        def reject(message: Mapping[str, object]) -> None:
            with pytest.raises(self.p.HandoffError):
                self.p.listener_from_prepare(message)

        invalid = (
            {},
            {"listener_fd": -1},
            {"listener_fd": "37"},
        )
        for message in invalid:
            reject(message)

    def test_control_message_helpers_reject_invalid_framing_and_round_trip(self) -> None:
        target = io.BytesIO()
        self.p.write_control_message(target, {"type": "commit"})
        assert self.p.read_control_message(io.BytesIO(target.getvalue())) == {"type": "commit"}

        def reject(case: tuple[bytes, type[Exception]]) -> None:
            raw, error = case
            with pytest.raises(error):
                self.p.read_control_message(io.BytesIO(raw))

        invalid = (
            (b"", EOFError),
            (b"x" * (self.p.HANDOFF_CONTROL_MAX_BYTES + 1), self.p.HandoffError),
            (b"{\n", self.p.HandoffError),
            (b"[]\n", self.p.HandoffError),
        )
        for case in invalid:
            reject(case)
        with pytest.raises(self.p.HandoffError):
            self.p.write_control_message(
                io.BytesIO(), {"value": "x" * self.p.HANDOFF_CONTROL_MAX_BYTES}
            )

    def test_child_protocol_accepts_finalize_and_rejects_invalid_commands(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        context = entrypoint_module._handoff_context()
        prepare = {
            "type": "prepare",
            "protocol_version": handoff_module.HANDOFF_PROTOCOL_VERSION,
            "transaction_id": "txn-child",
            "release": entrypoint_module.release_version(),
            "serving_payload_sha256": entrypoint_module.loaded_serving_payload_sha256(),
            "release_receipt_sha256": entrypoint_module.release_receipt_sha256(),
            "manifest_sha256": context.payload_manifest_sha256(),
            "listener_fd": 37,
        }

        def run(
            *commands: Mapping[str, object],
            valid_prepare: bool = True,
            server: MockType | None = None,
        ) -> tuple[int, MockType, list[dict[str, object]]]:
            handoff_module.reset_session_to_idle()
            first = prepare if valid_prepare else {**prepare, "protocol_version": 1}
            raw = b"".join(
                json.dumps(message, separators=(",", ":")).encode() + b"\n"
                for message in (first, *commands)
            )
            fake_stdin = mocker.Mock(buffer=io.BytesIO(raw))
            fake_stdout = mocker.Mock(buffer=io.BytesIO())
            fake_server = server or cast("MockType", mocker.Mock())
            fake_server.server_address = ("127.0.0.1", 8792)
            object.__setattr__(context, "server_factory", lambda _listener: fake_server)
            mocker.patch.object(sys, "stdin", fake_stdin)
            mocker.patch.object(sys, "stdout", fake_stdout)
            mocker.patch.object(handoff_module, "listener_from_prepare", return_value=mocker.Mock())
            mocker.patch.object(handoff_module, "serve_with_resume")
            probe = mocker.patch.object(
                handoff_module,
                "probe_health",
                return_value={"pid": os.getpid()},
            )
            thread_cls = mocker.patch("threading.Thread")
            result = handoff_module.run_child(context)
            assert thread_cls.return_value.start.call_count == int({"type": "commit"} in commands)
            if {"type": "commit"} in commands:
                probe.assert_called_once_with(
                    8792,
                    timeout_seconds=handoff_module.HANDOFF_READY_TIMEOUT_SECONDS,
                    expected={
                        "pid": os.getpid(),
                        "handoff_protocol_version": handoff_module.HANDOFF_PROTOCOL_VERSION,
                        "handoff_transaction_id": prepare["transaction_id"],
                        "release": prepare["release"],
                        "serving_payload_sha256": prepare["serving_payload_sha256"],
                        "release_receipt_sha256": prepare["release_receipt_sha256"],
                        "payload_manifest_sha256": prepare["manifest_sha256"],
                        "handoff_state": "serving",
                        "accepting": True,
                        "draining": False,
                    },
                )
            else:
                probe.assert_not_called()
            return (
                result,
                fake_server,
                [json.loads(line) for line in fake_stdout.buffer.getvalue().splitlines()],
            )

        result, server, messages = run({"type": "commit"}, {"type": "finalize"})
        assert result == 0
        assert [message["type"] for message in messages] == [
            "started",
            "ready",
            "serving",
            "finalized",
        ]
        server.server_close.assert_not_called()

        for commands, valid_prepare in (
            ((), False),
            (({"type": "unexpected"},), True),
            (({"type": "commit"}, {"type": "abort"}), True),
            (({"type": "commit"}, {"type": "unexpected"}), True),
        ):
            with subtests.test(commands=commands, valid_prepare=valid_prepare):
                result, server, _ = run(*commands, valid_prepare=valid_prepare)
                assert result == 1
                assert server.server_close.call_count == int(valid_prepare)

        failed = mocker.Mock()
        failed.shutdown.side_effect = OSError
        failed.server_close.side_effect = OSError
        result, failed, _ = run({"type": "commit"}, {"type": "abort"}, server=failed)
        assert result == 1
        failed.shutdown.assert_called_once()
        failed.server_close.assert_called_once()

        # After FINALIZE the transaction is complete: a failure in the listener's serving life
        # propagates as it does for the normal listener, and the transaction's rollback does
        # not run.
        serving_failure = RuntimeError("serving life failed after finalize")
        mocker.patch.object(handoff_module, "serve_with_resume", side_effect=serving_failure)
        handoff_module.reset_session_to_idle()
        raw = b"".join(
            json.dumps(message, separators=(",", ":")).encode() + b"\n"
            for message in (prepare, {"type": "commit"}, {"type": "finalize"})
        )
        finalized_server = cast("MockType", mocker.Mock())
        finalized_server.server_address = ("127.0.0.1", 8792)
        object.__setattr__(context, "server_factory", lambda _listener: finalized_server)
        mocker.patch.object(sys, "stdin", mocker.Mock(buffer=io.BytesIO(raw)))
        mocker.patch.object(sys, "stdout", mocker.Mock(buffer=io.BytesIO()))
        with pytest.raises(RuntimeError) as raised:
            handoff_module.run_child(context)
        assert raised.value is serving_failure
        finalized_server.shutdown.assert_not_called()
        finalized_server.server_close.assert_not_called()
