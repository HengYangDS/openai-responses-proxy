"""Native kill injections: an interrupted lifecycle command recovers to one bounded state.

Each test times its ``SIGKILL`` by the state it waits for, because the released executable
carries no injection hook (design D8). The unit injections in
``tests.lifecycle.transaction.test_failure_injection`` enumerate every durable write point.
"""

from __future__ import annotations

import os
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.lifecycle import control
from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.supervision import process
from openai_responses_proxy.runtime.process_environment import native_process_environment
from tests.lifecycle.fixtures import listing_with_digests
from tests.release.fixtures import ROOT
from tests.release.fixtures import native_service_projection
from tests.release.fixtures import preserve_native_host_projection
from tests.release.fixtures import run_command
from tests.release.fixtures import runtime_context_for
from tests.release.fixtures import signed_asset
from tests.release.fixtures import signing_inputs
from tests.serving.handoff.fixtures import free_port
from tools.release.verification import cleanup_runtime

if TYPE_CHECKING:
    from collections.abc import Callable

    from openai_responses_proxy.lifecycle import context as runtime_context

pytestmark = [
    pytest.mark.usefixtures(preserve_native_host_projection.__name__),
    pytest.mark.native_distribution,
]

WAIT_SECONDS = 180.0
POLL_SECONDS = 0.01
SETTLE_SECONDS = 10.0
SETTLE_POLL_SECONDS = 0.1


def _next_patch(version: str) -> str:
    major, minor, patch = version.split(".")
    return f"{major}.{minor}.{int(patch) + 1}"


def _candidate_appeared(ctx: runtime_context.InstallationContext) -> bool:
    try:
        return any(entry.is_dir() for entry in generation.root(ctx).iterdir())
    except FileNotFoundError:
        return False


def _temporaries(root: Path) -> list[str]:
    """Return every atomic write's temporary file below ``root``."""
    try:
        return sorted(
            path.relative_to(root).as_posix() for path in root.rglob("*") if ".tmp-" in path.name
        )
    except OSError:
        return []


def _settled(condition: Callable[[], bool], *, seconds: float = SETTLE_SECONDS) -> bool:
    deadline = time.monotonic() + seconds
    while True:
        if condition():
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(SETTLE_POLL_SECONDS)


class _Isolated:
    """One isolated native control root, its environment and its signed assets."""

    def __init__(self, tmp_path: Path) -> None:
        value = os.environ.get("OPENAI_RESPONSES_PROXY_NATIVE_EXECUTABLE")
        assert value is not None, "native executable must be supplied by release session"
        self.executable = Path(value).resolve(strict=True)
        self.bundle = self.executable.parent
        self.home = tmp_path / "home"
        self.install = tmp_path / "payload"
        self.state = tmp_path / "state"
        self.home.mkdir()
        self.port = free_port()
        self.ctx = runtime_context_for(self.home, self.install, self.state, self.port)
        self.environment = native_process_environment(
            user_home=self.home,
            install_root=self.install,
            state_root=self.state,
        )
        self.key, self.trust, self.anchor = signing_inputs(tmp_path)
        self.version = (ROOT / "VERSION").read_text(encoding="ascii").strip()

    def asset(self, version: str) -> Path:
        return signed_asset(
            self.bundle,
            self.home.parent / f"assets-{version}",
            version=version,
            key=self.key,
            trust=self.trust,
        )

    def run(self, *arguments: str) -> dict[str, object]:
        return run_command(
            self.executable,
            self.environment,
            *arguments,
            "--port",
            str(self.port),
            "--json",
        )

    def install_asset(self, asset: Path) -> dict[str, object]:
        return self.run("install", "--asset", str(asset), "--trust-anchor", str(self.anchor))

    def kill_when(self, *arguments: str, ready: Callable[[], bool]) -> None:
        """SIGKILL one native command once ``ready`` first holds; refuse a widened window."""
        child = subprocess.Popen(
            [str(self.executable), *arguments, "--port", str(self.port), "--json"],
            env=self.environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        stderr = ""
        try:
            deadline = time.monotonic() + WAIT_SECONDS
            while not ready():
                if child.poll() is not None:
                    raise AssertionError(
                        f"{arguments[0]} finished before its kill window: {child.communicate()[1]}"
                    )
                if time.monotonic() >= deadline:
                    raise AssertionError(f"{arguments[0]} never reached its kill window")
                time.sleep(POLL_SECONDS)
            child.kill()
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()
            if child.stderr is not None and not child.stderr.closed:
                stderr = child.stderr.read()
                child.stderr.close()
        assert child.returncode is not None
        assert child.returncode < 0, f"{arguments[0]} exited {child.returncode}: {stderr}"

    def assert_recovered(self) -> None:
        assert records.status(self.ctx) is None
        assert not records.transaction_root(self.ctx).exists()
        assert not records.journal_path(self.ctx).exists()
        assert _temporaries(self.home.parent) == []


class TestKilledInstall:
    def test_install_killed_when_the_candidate_appears_recovers_exactly(
        self, tmp_path: Path
    ) -> None:
        native = _Isolated(tmp_path)
        absent = native_service_projection(native.ctx)
        assert absent == {
            "service_id": native.ctx.service_id,
            "status": "absent",
            "configured_executable": None,
            "processes": [],
        }
        before = listing_with_digests(native.install)
        asset = native.asset(native.version)

        with ExitStack() as cleanups:
            cleanups.callback(cleanup_runtime, native.ctx)

            native.kill_when(
                "install",
                "--asset",
                str(asset),
                "--trust-anchor",
                str(native.anchor),
                ready=lambda: _candidate_appeared(native.ctx),
            )
            result = native.run("recover")

            assert result["state"] in {"rolled_back", "finalized"}
            native.assert_recovered()
            if result["state"] == "rolled_back":
                assert listing_with_digests(native.install) == before
                assert _settled(lambda: native_service_projection(native.ctx) == absent)
                assert _settled(lambda: process.listener_pids(native.port) == [])
                assert native.run("status")["state"] == "not_installed"
            else:
                observed = native.run("status")
                assert observed["state"] == "running"
                assert observed["release"] == native.version
                runtime = observed["runtime"]
                assert isinstance(runtime, dict)
                assert process.listener_pids(native.port) == [runtime["pid"]]
                assert native_service_projection(native.ctx)["status"] == "running"


class TestKilledRollback:
    def test_rollback_killed_when_the_reverse_journal_appears_recovers_exactly(
        self, tmp_path: Path
    ) -> None:
        native = _Isolated(tmp_path)
        assert native.install_asset(native.asset(native.version))["state"] == "installed"
        successor = _next_patch(native.version)
        assert native.install_asset(native.asset(successor))["state"] == "upgraded"
        assert native.run("status")["release"] == successor
        before = listing_with_digests(native.install)
        projection = native_service_projection(native.ctx)
        listeners = process.listener_pids(native.port)

        with ExitStack() as cleanups:
            cleanups.callback(cleanup_runtime, native.ctx)

            native.kill_when(
                "rollback",
                "--to-release",
                native.version,
                ready=lambda: records.journal_path(native.ctx).exists(),
            )
            result = native.run("recover")

            assert result["state"] in {"closed", "not_required"}
            native.assert_recovered()
            observed = native.run("status")
            assert observed["state"] == "running"
            if result["state"] == "closed":
                assert observed["release"] == successor
                assert listing_with_digests(native.install) == before
                assert _settled(lambda: native_service_projection(native.ctx) == projection)
                assert _settled(lambda: process.listener_pids(native.port) == listeners)
            else:
                assert observed["release"] == native.version
                runtime = observed["runtime"]
                assert isinstance(runtime, dict)
                assert process.listener_pids(native.port) == [runtime["pid"]]


class TestKilledReload:
    def test_reload_killed_when_a_successor_listener_appears_serves_one_listener(
        self, tmp_path: Path
    ) -> None:
        native = _Isolated(tmp_path)
        installed = native.install_asset(native.asset(native.version))
        assert installed["state"] == "installed"
        predecessor = installed["runtime"]
        assert isinstance(predecessor, dict)
        predecessor_pid = predecessor.get("pid")
        assert type(predecessor_pid) is int
        before = listing_with_digests(native.install)
        service = native_service_projection(native.ctx)
        assert service["status"] == "running"

        with ExitStack() as cleanups:
            cleanups.callback(cleanup_runtime, native.ctx)

            native.kill_when(
                "reload",
                ready=lambda pid=predecessor_pid: any(
                    listener != pid for listener in process.listener_pids(native.port)
                ),
            )

            # No transaction began: recovery has nothing to converge, and changes nothing.
            assert native.run("recover")["state"] == "not_required"
            native.assert_recovered()

            # The predecessor's own commit thread finishes the handoff its controller stopped
            # waiting for, so the successor serves on its own.
            def handoff_converged(old_pid: int) -> bool:
                runtime = control.read_runtime(native.ctx)
                if not isinstance(runtime, dict):
                    return False
                pid = runtime.get("pid")
                if type(pid) is not int:
                    return False
                return pid != old_pid and process.listener_pids(native.port) == [pid]

            assert _settled(lambda: handoff_converged(predecessor_pid))
            observed = native.run("status")
            assert observed["state"] == "running"
            assert observed["release"] == native.version
            runtime = observed["runtime"]
            assert isinstance(runtime, dict)
            assert process.listener_pids(native.port) == [runtime["pid"]]

            # The native service declaration is untouched: the killed controller never rebinds.
            rebound = native_service_projection(native.ctx)
            assert rebound["service_id"] == service["service_id"]
            assert rebound["status"] == service["status"]
            assert rebound["configured_executable"] == service["configured_executable"]
            assert listing_with_digests(native.install) == before
