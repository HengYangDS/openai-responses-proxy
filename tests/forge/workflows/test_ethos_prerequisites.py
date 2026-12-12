"""Commit admission reaches a package source only for an ETHOS prerequisite the image lacks."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

from tests.forge.workflows.fixtures import _prerequisite_commands

if TYPE_CHECKING:
    from pathlib import Path

# The packages that ETHOS's Linux distribution expects, in the model's order.
PACKAGES = ("git", "libatomic1", "openssh-client")
# Each peer's shell options: GitHub runs a step with `bash -e`, GitLab with `set -eo pipefail`.
PEER_SHELLS = {"github": ("bash", "-e", "-c"), "gitlab": ("bash", "-e", "-o", "pipefail", "-c")}
# Stand-ins for the image's tools: dpkg-query answers from INSTALLED, apt-get records each call
# (with the sudo that reached it) and fails a refresh with UPDATE_STATUS.
FAKE_DPKG_QUERY = """#!/bin/sh
[ "$1 $2 $3" = '-W -f ${db:Status-Status}' ] || exit 2
case " $INSTALLED " in
  *" $4 "*) printf installed ;;
  *) echo "dpkg-query: no packages found matching $4" >&2; exit 1 ;;
esac
"""
FAKE_APT_GET = """#!/bin/sh
printf '%sapt-get %s\\n' "${SUDO_PREFIX:-}" "$*" >> "$CALLS"
if [ "$1" = update ]; then exit "$UPDATE_STATUS"; fi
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


@pytest.mark.parametrize("peer", ["github", "gitlab"])
@pytest.mark.parametrize(
    ("installed", "update_status", "calls"),
    [
        (PACKAGES, 0, ()),
        (
            ("git", "libatomic1"),
            0,
            ("apt-get update -qq", "apt-get install -qq -y --no-install-recommends openssh-client"),
        ),
        (("git",), 100, ("apt-get update -qq",)),
    ],
    ids=["all-present", "one-missing", "refresh-fails"],
)
def test_apt_is_reached_only_for_missing_packages(
    peer: str,
    installed: tuple[str, ...],
    update_status: int,
    calls: tuple[str, ...],
    tmp_path: Path,
) -> None:
    """An image carrying every prerequisite contacts no package source; a failed refresh stops."""
    for name, body in (
        ("dpkg-query", FAKE_DPKG_QUERY),
        ("apt-get", FAKE_APT_GET),
        ("sudo", FAKE_SUDO),
    ):
        tool = tmp_path / name
        tool.write_text(body)
        tool.chmod(0o755)
    log = tmp_path / "calls"
    log.touch()

    result = subprocess.run(
        (*PEER_SHELLS[peer], _prerequisite_commands()[peer]),
        env={
            "PATH": f"{tmp_path}:/usr/bin:/bin",
            "INSTALLED": " ".join(installed),
            "CALLS": str(log),
            "UPDATE_STATUS": str(update_status),
        },
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=30,
    )

    missing = " ".join(package for package in PACKAGES if package not in installed)
    prefix = "sudo " if peer == "github" else ""
    assert result.returncode == update_status, result.stderr
    assert log.read_text().splitlines() == [prefix + call for call in calls]
    assert result.stdout.splitlines()[0] == (
        f"installing: {missing}" if missing else f"present: {' '.join(PACKAGES)}"
    )
