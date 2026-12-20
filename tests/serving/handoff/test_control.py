"""Loopback handoff control handler contracts."""

from __future__ import annotations

import io
import json
import socket
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING

from openai_responses_proxy.relay import downstream
from openai_responses_proxy.serving import control
from openai_responses_proxy.serving.handoff import protocol as handoff_protocol_module
from tests.serving.handoff.fixtures import LIVENESS_SECONDS
from tests.serving.handoff.fixtures import entrypoint_module
from tests.serving.handoff.fixtures import expected_metadata
from tests.serving.handoff.fixtures import fake_handler
from tests.serving.handoff.fixtures import handoff_module

if TYPE_CHECKING:
    import pytest
    from pytest_mock import MockerFixture

ROOT = Path(__file__).resolve().parents[3]
_OVERLONG_NUMBER = b'{"lease_seconds": ' + b"9" * 4301 + b"}"


class TestHandoffControlHandler:
    def setup_method(self) -> None:
        self.bindings = control.Bindings(
            runtime_status=entrypoint_module.runtime_status,
            handoff_context=entrypoint_module._handoff_context,
        )

    def test_handler_transfers_ownership_before_acknowledging_ready(
        self, *, mocker: MockerFixture
    ) -> None:
        order = []
        handler = fake_handler(expected_metadata(), mocker=mocker)
        handler.wfile.write.side_effect = lambda chunk: order.append(("write", chunk))
        handler.wfile.flush.side_effect = lambda: order.append(("flush", None))
        expected = expected_metadata()
        prepared = {"child": mocker.Mock(runtime_pid=999), "expected": expected}
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        mocker.patch.object(handoff_module, "prepare", return_value=prepared)
        thread_cls = mocker.patch("threading.Thread")
        thread_cls.return_value.start.side_effect = lambda: order.append(("start", None))
        control.prepare_handoff(handler, self.bindings)
        assert [event for event, _ in order] == ["start", "write", "flush"]
        body = json.loads(order[1][1])
        assert (
            handler.send_response.call_args.args[0],
            body["child_pid"],
            body["transaction_id"],
        ) == (
            202,
            999,
            expected["transaction_id"],
        )
        assert thread_cls.call_args.kwargs["target"] == handoff_module.commit

    def test_handler_aborts_the_child_and_answers_503_when_the_commit_thread_cannot_start(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        expected = expected_metadata()
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        cases = (
            ("confirmed", None),
            (
                "unconfirmed",
                handoff_module.HandoffError("handoff child could not be confirmed exited"),
            ),
        )
        for name, discard_failure in cases:
            with subtests.test(case=name):
                child = mocker.Mock(runtime_pid=999)
                prepared = {"child": child, "expected": expected}
                mocker.patch.object(handoff_module, "prepare", return_value=prepared)
                discard = mocker.patch.object(
                    handoff_module, "discard_preparation", side_effect=discard_failure
                )
                thread_cls = mocker.patch("threading.Thread")
                thread_cls.return_value.start.side_effect = RuntimeError("can't start new thread")
                handler = fake_handler(expected, mocker=mocker)
                written = []
                handler.wfile.write.side_effect = written.append
                control.prepare_handoff(handler, self.bindings)
                discard.assert_called_once_with(child)
                handler.send_response.assert_called_once_with(503)
                assert json.loads(b"".join(written)) == {
                    "ok": False,
                    "error": "handoff_prepare_failed",
                }

    def test_handler_keeps_commit_after_ready_response_disconnect(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        """Every form of a client's close leaves the commit to run."""
        expected = expected_metadata()
        prepared = {"child": mocker.Mock(runtime_pid=999), "expected": expected}
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        mocker.patch.object(handoff_module, "prepare", return_value=prepared)
        thread_cls = mocker.patch("threading.Thread")
        for closed in downstream.CLIENT_CLOSED:
            with subtests.test(closed=closed.__name__):
                thread_cls.reset_mock()
                handler = fake_handler(expected, mocker=mocker)
                handler.wfile.write.side_effect = closed("controller disconnected")

                control.prepare_handoff(handler, self.bindings)

                thread_cls.return_value.start.assert_called_once_with()
                assert thread_cls.call_args.kwargs["target"] == handoff_module.commit

    def test_handler_refuses_json_the_decoder_cannot_descend(
        self, *, mocker: MockerFixture
    ) -> None:
        """A decoder that refuses the nesting is a request the handler answers and never reads.

        The control body limit keeps a real body under the interpreter's depth, so the
        decoder is made to raise and the handler's own refusal is proved.
        """
        fake_self = fake_handler({}, mocker=mocker)
        fake_self.headers = {**fake_self.headers, "Content-Length": "2"}
        fake_self.rfile = io.BytesIO(b"{}")
        mocker.patch.object(control.json, "loads", side_effect=RecursionError)
        prepare = mocker.patch.object(handoff_module, "prepare")
        control.prepare_handoff(fake_self, self.bindings)
        prepare.assert_not_called()
        fake_self.send_error.assert_called_once_with(400, "invalid handoff JSON")

    def test_handler_rejects_non_loopback_clients(self, *, mocker: MockerFixture) -> None:
        handler = fake_handler(expected_metadata(), mocker=mocker)
        handler.client_address = ("example.invalid", 51234)
        prepare = mocker.patch.object(handoff_module, "prepare")
        control.prepare_handoff(handler, self.bindings)
        prepare.assert_not_called()
        assert handler.send_error.call_args.args[0] == 403

    def test_handler_returns_409_when_a_handoff_is_already_in_progress(
        self, *, mocker: MockerFixture
    ) -> None:
        fake_self = fake_handler(expected_metadata(), mocker=mocker)
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        mocker.patch.object(
            handoff_module,
            "prepare",
            side_effect=handoff_module.HandoffConflictError("a handoff is already in progress"),
        )
        control.prepare_handoff(fake_self, self.bindings)
        fake_self.send_response.assert_called_once_with(409)

    def test_handler_bounds_the_predecessor_lease(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        prepare = mocker.patch.object(
            handoff_module,
            "prepare",
            side_effect=handoff_module.HandoffError("child failed"),
        )
        for lease, expected in (
            ({}, 30),
            ({"lease_seconds": None}, 30),
            ({"lease_seconds": "invalid"}, 30),
            ({"lease_seconds": [41]}, 30),
            ({"lease_seconds": 0}, 1),
            ({"lease_seconds": 41}, 41),
            ({"lease_seconds": 41.5}, 41.5),
            ({"lease_seconds": True}, 30),
            ({"lease_seconds": 10**400}, 30),
            ({"lease_seconds": "9999"}, 900),
            ({"lease_seconds": float("inf")}, 30),
            ({"lease_seconds": float("nan")}, 30),
        ):
            with subtests.test(lease=lease):
                handler = fake_handler({**expected_metadata(), **lease}, mocker=mocker)
                control.prepare_handoff(handler, self.bindings)
                bounded = prepare.call_args.kwargs["lease_seconds"]
                assert bounded == expected
                assert type(bounded) is float

    def test_handler_bounds_the_readiness_timeout(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        prepare = mocker.patch.object(
            handoff_module,
            "prepare",
            side_effect=handoff_module.HandoffError("child failed"),
        )
        for timeout, expected in (
            ({}, 30.0),
            ({"timeout_seconds": None}, 30.0),
            ({"timeout_seconds": "invalid"}, 30.0),
            ({"timeout_seconds": [5]}, 30.0),
            ({"timeout_seconds": True}, 30.0),
            ({"timeout_seconds": 0}, 0.1),
            ({"timeout_seconds": 2.5}, 2.5),
            ({"timeout_seconds": "9999"}, 120.0),
            ({"timeout_seconds": float("inf")}, 30.0),
            ({"timeout_seconds": float("nan")}, 30.0),
            ({"timeout_seconds": 10**400}, 30.0),
        ):
            with subtests.test(timeout=timeout):
                handler = fake_handler({**expected_metadata(), **timeout}, mocker=mocker)
                control.prepare_handoff(handler, self.bindings)
                bounded = prepare.call_args.kwargs["timeout_seconds"]
                assert bounded == expected
                assert type(bounded) is float

    def test_status_control_serializes_the_bound_runtime_snapshot(
        self, *, mocker: MockerFixture
    ) -> None:
        fake_self = fake_handler({}, mocker=mocker)
        bindings = control.Bindings(
            runtime_status=lambda: {"ok": True, "pid": 42},
            handoff_context=entrypoint_module._handoff_context,
        )
        control.send_status(fake_self, bindings)
        fake_self.send_response.assert_called_once_with(200)
        assert json.loads(fake_self.wfile.write.call_args.args[0]) == {
            "ok": True,
            "pid": 42,
        }

    def test_handler_rejects_invalid_control_envelopes_before_prepare(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        cases = (
            ({"Content-Length": "not-an-int"}, b"{}", 400),
            ({"Content-Length": "0"}, b"", 400),
            (
                {"Content-Length": str(handoff_protocol_module.HANDOFF_CONTROL_MAX_BYTES + 1)},
                b"",
                413,
            ),
            ({"Content-Length": "2"}, b"{", 400),
            ({"Content-Length": "1"}, b"{", 400),
            ({"Content-Length": "2"}, b"[]", 400),
            # A number that Python refuses to convert is no JSON that the handler reads.
            ({"Content-Length": str(len(_OVERLONG_NUMBER))}, _OVERLONG_NUMBER, 400),
        )
        for headers, raw, expected_status in cases:
            with subtests.test(headers=headers, raw=raw[:16]):
                fake_self = fake_handler({}, mocker=mocker)
                fake_self.headers = {**fake_self.headers, **headers}
                fake_self.rfile = io.BytesIO(raw)
                prepare = mocker.patch.object(handoff_module, "prepare")
                control.prepare_handoff(fake_self, self.bindings)
                prepare.assert_not_called()
                fake_self.send_error.assert_called_once()
                assert fake_self.send_error.call_args.args[0] == expected_status

        unknown = fake_handler({**expected_metadata(), "unexpected": True}, mocker=mocker)
        prepare = mocker.patch.object(handoff_module, "prepare")
        control.prepare_handoff(unknown, self.bindings)
        prepare.assert_not_called()
        unknown.send_error.assert_called_once_with(400, "handoff request contains unknown fields")

    def test_handler_refuses_an_envelope_that_stalls_past_its_receive_bound(
        self, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(handoff_protocol_module, "HANDOFF_CONTROL_RECEIVE_TIMEOUT_SECONDS", 0.2)
        prepare = mocker.patch.object(handoff_module, "prepare")
        server_side, client_side = socket.socketpair()
        # The controller ends its body after three seconds at the latest, so a reader without its
        # own bound fails with an incomplete envelope instead of hanging the test.
        end_of_body = threading.Timer(3, client_side.shutdown, args=(socket.SHUT_WR,))
        with server_side, client_side, server_side.makefile("rb") as rfile:
            handler = fake_handler(expected_metadata(), mocker=mocker)
            handler.connection = server_side
            handler.rfile = rfile
            client_side.sendall(b"{")
            end_of_body.start()
            begin = time.monotonic()
            control.prepare_handoff(handler, self.bindings)
            elapsed = time.monotonic() - begin
            end_of_body.cancel()
            end_of_body.join()
        prepare.assert_not_called()
        handler.send_error.assert_called_once_with(408, "handoff request was not received in time")
        assert elapsed < LIVENESS_SECONDS

    def test_handler_rejects_disk_mismatch_and_projects_non_conflict_prepare_failure(
        self, *, mocker: MockerFixture
    ) -> None:
        mismatch = fake_handler(expected_metadata(), mocker=mocker)
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=False)
        prepare = mocker.patch.object(handoff_module, "prepare")
        control.prepare_handoff(mismatch, self.bindings)
        prepare.assert_not_called()
        mismatch.send_error.assert_called_once_with(
            409, "handoff request does not match the current disk payload"
        )

        failed = fake_handler(
            {**expected_metadata(), "timeout_seconds": "999", "lease_seconds": "17"},
            mocker=mocker,
        )
        written = []
        failed.wfile.write.side_effect = written.append
        mocker.patch.object(handoff_module, "disk_payload_matches_expected", return_value=True)
        prepare = mocker.patch.object(
            handoff_module,
            "prepare",
            side_effect=handoff_module.HandoffError("child failed"),
        )
        control.prepare_handoff(failed, self.bindings)
        assert prepare.call_args.kwargs["timeout_seconds"] == 120.0
        assert prepare.call_args.kwargs["lease_seconds"] == 17
        failed.send_response.assert_called_once_with(503)
        assert json.loads(b"".join(written))["error"] == "handoff_prepare_failed"
