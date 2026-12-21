"""Compose native Python checks and original reports within the owning Nox session."""

from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import unquote
from urllib.parse import urlsplit

from openai_responses_proxy.serving.digest import is_sha256
from tools.git_environment import isolated_repository_environment

if TYPE_CHECKING:
    from collections.abc import Mapping

    import nox

ROOT = Path(__file__).resolve().parents[2]
ROOTS = ("src/openai_responses_proxy", "tools", "tests", "noxfile.py")
RUFF_CONFIG = ROOT / ".config/checks/ruff/ruff.toml"
TY_CONFIG = ROOT / ".config/checks/ty/ty.toml"
COVERAGE_CONFIG = ROOT / ".config/checks/coverage/coverage.toml"
COVERAGE_POLICY = ROOT / ".config/checks/coverage/policy.toml"
COVERAGE_TOOL = ROOT / "tools/quality/branch_coverage.py"
PYTEST_CONFIG = ROOT / ".config/checks/pytest/pytest.toml"
# The selection every portable run uses: no native distribution, observer or repository toolchain.
PORTABLE_MARKERS = "not native_distribution and not native_observer and not repository_toolchain"
OBSERVER_REQUIREMENT = "ETHOS_NATIVE_OBSERVER_REQUIREMENT"
OBSERVER_MODULE = "ethos.domain.quality.nox"


def source_manifest(root: Path) -> dict[str, str]:
    """Bind installed-package admission to every current tracked source file."""
    source = Path(ROOTS[0])
    result = subprocess.run(
        ("git", "-C", str(root), "ls-files", "-z", "--", source.as_posix()),
        check=True,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        env=isolated_repository_environment(),
    )
    paths = tuple(root / path for path in result.stdout.split("\0") if path)
    if not paths or any(path.is_symlink() or not path.is_file() for path in paths):
        raise ValueError("installed source inventory is unavailable")
    return {
        path.relative_to(root / source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in paths
    }


def static(session: nox.Session, *, environment: Mapping[str, str], minimum_python: str) -> None:
    """Run one native policy and scope for editing feedback and full acceptance."""
    output = _output_directory(session)
    command = (
        "ruff",
        "check",
        "--config",
        str(RUFF_CONFIG),
        "--no-cache",
        ".",
    )
    if output is None:
        session.run(*command, env=environment)
    else:
        _static_report(session, command, output=output, environment=environment)
    session.run(
        "ruff",
        "format",
        "--config",
        str(RUFF_CONFIG),
        "--no-cache",
        "--check",
        ".",
        env=environment,
    )
    session.run("python", "-m", "tools.quality.text_layout", env=environment)
    session.run("python", "-m", "tools.quality.responsibilities", env=environment, silent=True)
    session.run("python", "-m", "tools.quality.hard_coding", env=environment, silent=True)
    session.run("python", "-m", "tools.quality.repository", env=environment)
    session.run(
        "ty",
        "check",
        "--config-file",
        str(TY_CONFIG),
        "--python-version",
        minimum_python,
        "--python-platform",
        "all",
        "--error-on-warning",
        "--no-progress",
        *ROOTS,
        env=environment,
    )


def behavior(
    session: nox.Session, *, environment: dict[str, str | None], require_coverage: bool = False
) -> None:
    """Execute pytest once, retaining its native reports and declared coverage policy."""
    output = _native_output(session, environment)
    measured = require_coverage or output is not None
    if measured:
        session.run("coverage", "erase", "--rcfile", str(COVERAGE_CONFIG), env=environment)
    session.run(
        *(
            ("coverage", "run", "--rcfile", str(COVERAGE_CONFIG), "-m", "pytest")
            if measured
            else ("python", "-m", "pytest")
        ),
        "-m",
        PORTABLE_MARKERS,
        "--rootdir",
        str(ROOT),
        "-c",
        str(PYTEST_CONFIG),
        *(
            (
                "-p",
                "ethos.surface.pytest.plugin",
                "--ethos-runtime-output",
                str(output / f"{session.name}-runtime.json"),
                "--ethos-native-session",
                _native_session(session),
                "--junitxml",
                str(output / f"{session.name}.xml"),
                "--report-log",
                str(output / f"{session.name}-pytest.jsonl"),
            )
            if output is not None
            else ()
        ),
        env=environment,
    )
    if require_coverage:
        session.run(
            "python",
            str(COVERAGE_TOOL),
            "report",
            "--configuration",
            str(COVERAGE_CONFIG),
            env=environment,
        )
        session.run(
            "python",
            str(COVERAGE_TOOL),
            "--policy",
            str(COVERAGE_POLICY),
            env=environment,
        )
    if output is not None:
        session.run(
            "python",
            str(COVERAGE_TOOL),
            "report",
            "--configuration",
            str(COVERAGE_CONFIG),
            "--xml",
            str(output / f"{session.name}-coverage.xml"),
            env=environment,
        )


def _native_output(session: nox.Session, environment: dict[str, str | None]) -> Path | None:
    """Select original checker output without a detached runtime record."""
    environment["ETHOS_NATIVE_OUTPUT_DIR"] = None
    output = _output_directory(session)
    if output is None:
        return None
    environment["COVERAGE_FILE"] = str(output / f".{session.name}.coverage")
    return output


def _static_report(
    session: nox.Session,
    command: tuple[str, ...],
    *,
    output: Path,
    environment: Mapping[str, str],
) -> None:
    """Run the supplied observer in this session's child, never in the Nox parent."""
    binary = Path(session.bin) / "ruff"
    session.run(
        "python",
        "-B",
        "-I",
        "-m",
        OBSERVER_MODULE,
        "run",
        "--runtime-output",
        str(output / f"{session.name}-ruff-runtime.json"),
        "--session",
        _native_session(session),
        "--configuration",
        str(RUFF_CONFIG),
        "--",
        str(binary),
        *command[1:],
        "--verbose",
        "--output-format",
        "sarif",
        "--output-file",
        str(output / f"{session.name}-ruff.sarif"),
        env=environment,
    )


def install_native_helpers(session: nox.Session) -> None:
    """Supply only the attempt-selected observer without changing dependencies."""
    if _output_directory(session) is None:
        return
    try:
        requirement = native_helper_requirement()
    except OSError, ValueError:
        session.error("native evidence requires the selected immutable ETHOS wheel")
    session.install(
        "--no-deps",
        requirement,
        env={"PYTHONNOUSERSITE": "1", "UV_NO_PROGRESS": "1"},
    )


def native_helper_requirement() -> str:
    """Verify the supplied observer's exact bytes before supplying another Nox child."""
    requirement = os.environ.get(OBSERVER_REQUIREMENT, "")
    selected = urlsplit(requirement.removeprefix("ethos @ "))
    digest = selected.fragment.removeprefix("sha256=")
    path = unquote(selected.path, errors="strict")
    wheel = Path(path)
    if (
        not requirement.startswith("ethos @ ")
        or selected.scheme != "file"
        or selected.netloc not in ("", "localhost")
        or selected.query
        or not selected.fragment.startswith("sha256=")
        or not wheel.is_absolute()
        or wheel.is_symlink()
        or not wheel.is_file()
        or wheel.suffix != ".whl"
        or not is_sha256(digest)
        or hashlib.sha256(wheel.read_bytes()).hexdigest() != digest
    ):
        raise ValueError("native helper wheel identity is invalid")
    return requirement


def _native_session(session: nox.Session) -> str:
    """Bind the concrete signature exposed by the original Nox session."""
    version = session.python
    if not isinstance(version, str):
        session.error("native evidence requires one concrete Python session")
    return session.name if session.name.endswith(f"-{version}") else f"{session.name}-{version}"


def _output_directory(session: nox.Session) -> Path | None:
    """Resolve the selected native report directory before any report producer runs."""
    selected = os.environ.get("ETHOS_NATIVE_OUTPUT_DIR", "")
    if not selected:
        return None
    output = Path(selected)
    if not output.is_absolute() or not output.is_dir() or output.is_symlink():
        session.error("native output directory is unavailable")
    return output
