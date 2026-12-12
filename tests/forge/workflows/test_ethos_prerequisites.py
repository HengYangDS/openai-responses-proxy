"""Commit admission reaches a package source only for an ETHOS prerequisite the image lacks."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING
from typing import NamedTuple

import pytest

from tests.forge.workflows.fixtures import _prerequisite_commands

if TYPE_CHECKING:
    from pathlib import Path

# The packages that ETHOS's Linux distribution expects, in the model's order.
PACKAGES = ("git", "libatomic1", "openssh-client")
INSTALLED = dict.fromkeys(PACKAGES, "installed")
REFRESH = "apt-get update -qq"
INSTALL = "apt-get install -qq -y --no-install-recommends"
# Each peer's shell options: GitHub runs a step with `bash -e`, GitLab with `set -eo pipefail`.
PEER_SHELLS = {"github": ("bash", "-e", "-c"), "gitlab": ("bash", "-e", "-o", "pipefail", "-c")}
# Stand-ins for the image's tools. dpkg-query refuses a name without the native architecture and
# answers each qualified package with its word from STATUSES (exit 0) or "not found" (exit 1);
# apt-get records each call with the sudo that reached it and fails as UPDATE_STATUS and
# INSTALL_STATUS say.
FAKE_DPKG = """#!/bin/sh
[ "$1" = --print-architecture ] && echo "$ARCH"
"""
FAKE_DPKG_QUERY = """#!/bin/sh
[ "$1 $2 $3" = '-W -f ${db:Status-Status}' ] || exit 2
case "$4" in
  *:"$ARCH") name=${4%:"$ARCH"} ;;
  *) echo "dpkg-query: unqualified $4" >&2; exit 2 ;;
esac
case " $STATUSES " in
  *" $name="*) word=${STATUSES#*"$name="}; printf '%s' "${word%% *}" ;;
  *) echo "dpkg-query: no packages found matching $4" >&2; exit 1 ;;
esac
"""
FAKE_APT_GET = """#!/bin/sh
printf '%sapt-get %s\\n' "${SUDO_PREFIX:-}" "$*" >> "$CALLS"
case "$1" in
  update) exit "$UPDATE_STATUS" ;;
  install) exit "$INSTALL_STATUS" ;;
esac
"""
FAKE_SUDO = """#!/bin/sh
SUDO_PREFIX='sudo ' exec "$@"
"""


def test_both_peers_project_one_command_apart_from_privilege() -> None:
    """Both peers run the same command; only GitHub's package-manager calls carry sudo."""
    commands = _prerequisite_commands()
    assert commands["github"].count("sudo ") == commands["github"].count("sudo apt-get ") == 2
    assert commands["github"].replace("sudo apt-get ", "apt-get ") == commands["gitlab"]
    assert f"for package in {' '.join(PACKAGES)}; do" in commands["gitlab"]


class Case(NamedTuple):
    """One image state and its package-manager outcome, and what the step must do with them."""

    statuses: dict[str, str]
    missing: tuple[str, ...] = ()
    calls: tuple[str, ...] = ()
    update_status: int = 0
    install_status: int = 0


CASES = {
    "all-present": Case(INSTALLED),
    "unknown-package": Case(
        {"git": "installed", "libatomic1": "installed"},
        ("openssh-client",),
        (REFRESH, f"{INSTALL} openssh-client"),
    ),
    "not-installed": Case(
        {**INSTALLED, "openssh-client": "not-installed"},
        ("openssh-client",),
        (REFRESH, f"{INSTALL} openssh-client"),
    ),
    "config-files-and-half-installed": Case(
        {**INSTALLED, "git": "config-files", "libatomic1": "half-installed"},
        ("git", "libatomic1"),
        (REFRESH, f"{INSTALL} git libatomic1"),
    ),
    "refresh-fails": Case(
        {"git": "installed"}, ("libatomic1", "openssh-client"), (REFRESH,), update_status=100
    ),
    "install-fails": Case(
        {"git": "installed", "libatomic1": "installed"},
        ("openssh-client",),
        (REFRESH, f"{INSTALL} openssh-client"),
        install_status=100,
    ),
}


@pytest.mark.parametrize("peer", ["github", "gitlab"])
@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_apt_is_reached_only_for_missing_packages(peer: str, case: Case, tmp_path: Path) -> None:
    """Only an exact `installed` is present; a failed refresh or install stops the job."""
    for name, body in (
        ("dpkg", FAKE_DPKG),
        ("dpkg-query", FAKE_DPKG_QUERY),
        ("apt-get", FAKE_APT_GET),
        ("sudo", FAKE_SUDO),
    ):
        tool = tmp_path / name
        tool.write_text(body)
        tool.chmod(0o755)
    log = tmp_path / "calls"
    log.touch()
    # The job's next line runs in the same shell; it must find no positional parameter left.
    script = _prerequisite_commands()[peer] + '\necho "left: $#"'

    result = subprocess.run(
        (*PEER_SHELLS[peer], script),
        env={
            "PATH": f"{tmp_path}:/usr/bin:/bin",
            "ARCH": "arm64",
            "STATUSES": " ".join(f"{name}={word}" for name, word in case.statuses.items()),
            "CALLS": str(log),
            "UPDATE_STATUS": str(case.update_status),
            "INSTALL_STATUS": str(case.install_status),
        },
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=30,
    )

    prefix = "sudo " if peer == "github" else ""
    expected_status = case.update_status or (case.install_status if case.missing else 0)
    assert result.returncode == expected_status, result.stderr
    assert log.read_text().splitlines() == [prefix + call for call in case.calls]
    lines = result.stdout.splitlines()
    assert lines[0] == (
        f"installing: {' '.join(case.missing)}"
        if case.missing
        else f"present: {' '.join(PACKAGES)}"
    )
    assert lines[1:] == ([] if expected_status else ["left: 0"])
