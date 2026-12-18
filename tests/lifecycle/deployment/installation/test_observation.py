"""Exact serving observation and controller-loss resolution."""

from __future__ import annotations

import http.client
import urllib.error
from typing import TYPE_CHECKING
from typing import Self

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import control
from openai_responses_proxy.lifecycle.deployment import apply
from openai_responses_proxy.lifecycle.supervision import process
from tests.lifecycle.deployment.installation.fixtures import FakeTransaction
from tests.lifecycle.deployment.installation.fixtures import ReleasedDeploymentFixture

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestReleasedDeployment(ReleasedDeploymentFixture):
    def test_request_handoff_resolves_finalized_rolled_back_and_unknown(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        current = self.current_runtime()
        expected = FakeTransaction(self.ctx).expected
        successor = self.successor()
        source_listener = process.OwnedProcess(111, self.ctx.executable, 1.0)
        for response, resolution, expected_result in (
            ({"runtime": successor}, None, successor),
            ({"runtime": None}, ("finalized", successor), successor),
        ):
            with subtests.test(resolution=resolution):
                mocker.patch.object(apply.handoff, "request", return_value=response)
                mocker.patch.object(
                    apply.handoff,
                    "resolve_after_controller_failure",
                    return_value=resolution,
                )
                assert (
                    apply.request_handoff(
                        self.ctx,
                        expected,
                        current=current,
                        source_listener=source_listener,
                        runtime_reader=lambda _ctx: current,
                        timeout_seconds=1,
                    )
                    == expected_result
                )

        original = errors.InstallError("handoff failed")
        mocker.patch.object(apply.handoff, "request", side_effect=original)
        resolver = mocker.patch.object(
            apply.handoff,
            "resolve_after_controller_failure",
            return_value=("rolled_back", current),
        )
        with pytest.raises(errors.InstallError, match="handoff failed"):
            apply.request_handoff(
                self.ctx,
                expected,
                current=current,
                source_listener=source_listener,
                runtime_reader=lambda _ctx: current,
                timeout_seconds=1,
            )
        # The resolver learns what ended the request: only a refusal proves that nothing began.
        assert resolver.call_args.kwargs["failure"] is original

        mocker.patch.object(
            apply.handoff,
            "resolve_after_controller_failure",
            return_value=("unknown", None),
        )
        with pytest.raises(apply.UnknownDeploymentOutcome):
            apply.request_handoff(
                self.ctx,
                expected,
                current=current,
                source_listener=source_listener,
                runtime_reader=lambda _ctx: current,
                timeout_seconds=1,
            )

    @pytest.mark.parametrize(
        "unobservable",
        [OSError("runtime record is unreadable"), errors.InstallError("runtime record is invalid")],
    )
    def test_request_handoff_preserves_an_unobservable_controller_failure_as_unknown(
        self, unobservable: Exception, *, mocker: MockerFixture
    ) -> None:
        current = self.current_runtime()
        original = errors.InstallError("handoff failed")
        mocker.patch.object(apply.handoff, "request", side_effect=original)
        mocker.patch.object(
            apply.handoff, "resolve_after_controller_failure", side_effect=unobservable
        )
        with pytest.raises(
            apply.UnknownDeploymentOutcome, match="outcome is unconfirmed"
        ) as raised:
            apply.request_handoff(
                self.ctx,
                FakeTransaction(self.ctx).expected,
                current=current,
                source_listener=process.OwnedProcess(111, self.ctx.executable, 1.0),
                runtime_reader=lambda _ctx: current,
                timeout_seconds=1,
            )
        assert raised.value.__cause__ is original

    def test_request_handoff_leases_the_predecessor_its_exchange_deadline(
        self, *, mocker: MockerFixture
    ) -> None:
        current = self.current_runtime()
        expected = FakeTransaction(self.ctx).expected
        self.ctx.upstream_timeout = 900.0
        request = mocker.patch.object(
            apply.handoff, "request", return_value={"runtime": self.successor()}
        )
        apply.request_handoff(
            self.ctx,
            expected,
            current=current,
            source_listener=process.OwnedProcess(111, self.ctx.executable, 1.0),
            runtime_reader=lambda _ctx: current,
            timeout_seconds=30,
        )
        assert request.call_args.kwargs["lease_seconds"] == 900.0

    def test_wait_for_serving_runtime_requires_exact_identity(
        self, *, mocker: MockerFixture
    ) -> None:
        expected = FakeTransaction(self.ctx).expected
        match = self.successor()
        snapshots = [
            None,
            {**match, "pid": True},
            {**match, "pid": 0},
            {**match, "pid": -1},
            {**match, "pid": "222"},
            {**match, "release": "wrong"},
            match,
        ]
        mocker.patch.object(process, "verified_proxy_listener_pids", side_effect=[[], [222]])
        capture = mocker.patch.object(
            process,
            "capture_executable",
            return_value=process.OwnedProcess(222, self.ctx.executable, 1.0),
        )
        mocker.patch.object(apply.time, "monotonic", side_effect=map(float, range(10)))
        mocker.patch.object(apply.time, "sleep")
        assert (
            apply.wait_for_serving_runtime(
                self.ctx,
                expected,
                runtime_reader=lambda _ctx: snapshots.pop(0),
                timeout_seconds=10,
            )
            == match
        )
        assert {call.args[0] for call in capture.call_args_list} == {222}

        mocker.patch.object(apply.time, "monotonic", side_effect=[0.0, 0.1, 0.2])
        with pytest.raises(errors.InstallError, match="SERVING identity"):
            apply.wait_for_serving_runtime(
                self.ctx,
                expected,
                runtime_reader=lambda _ctx: None,
                timeout_seconds=0.15,
            )

        mocker.patch.object(process, "verified_proxy_listener_pids", return_value=[222])
        mocker.patch.object(process, "capture_executable", return_value=None)
        mocker.patch.object(apply.time, "monotonic", side_effect=[0.0, 0.1, 0.2])
        with pytest.raises(errors.InstallError, match="SERVING identity"):
            apply.wait_for_serving_runtime(
                self.ctx,
                expected,
                runtime_reader=lambda _ctx: match,
                timeout_seconds=0.15,
            )

    def test_wait_for_serving_runtime_refuses_a_process_that_is_not_the_listener(
        self, *, mocker: MockerFixture
    ) -> None:
        """A matching health snapshot and process generation need the listener table too."""
        expected = FakeTransaction(self.ctx).expected
        match = self.successor()
        owned = process.OwnedProcess(222, self.ctx.executable, 1.0)
        mocker.patch.object(process, "verified_proxy_listener_pids", return_value=[])
        mocker.patch.object(process, "capture_executable", return_value=owned)
        mocker.patch.object(apply.time, "monotonic", side_effect=[0.0, 0.05, 0.2])
        mocker.patch.object(apply.time, "sleep")

        with pytest.raises(errors.InstallError, match="SERVING identity"):
            apply.wait_for_serving_runtime(
                self.ctx,
                expected,
                runtime_reader=lambda _ctx: match,
                timeout_seconds=0.1,
            )

    def test_read_runtime_accepts_only_http_200_json_objects(
        self, *, mocker: MockerFixture
    ) -> None:
        class Response:
            def __init__(self, status: int, payload: bytes) -> None:
                self.status, self.payload = status, payload

            def __enter__(self) -> Self:
                return self

            def __exit__(self, *_args: object) -> bool:
                return False

            def read(self) -> bytes:
                return self.payload

        open_request = mocker.patch.object(
            control.loopback,
            "open_request",
            return_value=Response(200, b'{"pid": 222}'),
        )
        assert control.read_runtime(self.ctx) == {"pid": 222}
        for response in (
            Response(204, b""),
            Response(200, b"[]"),
            Response(200, b"bad"),
        ):
            open_request.return_value = response
            assert control.read_runtime(self.ctx) is None
        for failure in (
            urllib.error.URLError("offline"),
            http.client.IncompleteRead(b"{"),
            http.client.RemoteDisconnected("closed"),
        ):
            open_request.side_effect = failure
            assert control.read_runtime(self.ctx) is None
