"""Repository quality-policy ownership and source inventory contracts."""

from __future__ import annotations

import json
import re
import subprocess
import tomllib
from pathlib import PurePath
from typing import TYPE_CHECKING

import pytest

from tests.quality.fixtures import ROOT
from tests.quality.fixtures import git as _git
from tools.git_environment import isolated_repository_environment
from tools.quality.repository import __main__ as repository_audit

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


def test_pytest_owns_temporary_directory_retirement(pytestconfig: pytest.Config) -> None:
    assert pytestconfig.getini("tmp_path_retention_policy") == "none"
    assert int(pytestconfig.getini("tmp_path_retention_count")) == 0


def test_current_repository_policy_is_internally_consistent() -> None:
    report = repository_audit.audit()
    assert report["policy_errors"] == []
    inventory_gaps = [gap for gap in report["gaps"] if gap.startswith("quality_inventory_")]
    untracked = _git(
        ROOT,
        "ls-files",
        "-z",
        "--others",
        "--exclude-standard",
        "--",
        "*.py",
        "openai_responses_proxy",
        "watchdog",
        "tools",
        "tests",
    ).stdout
    expected_untracked = sorted(
        path.decode() for path in untracked.split(b"\0") if path.endswith(b".py")
    )
    expected_gaps = []
    missing = sorted(
        path.decode()
        for path in _git(
            ROOT,
            "ls-files",
            "-z",
            "--deleted",
            "--",
            "*.py",
            "openai_responses_proxy",
            "watchdog",
            "tools",
            "tests",
        ).stdout.split(b"\0")
        if path.endswith(b".py")
    )
    if missing:
        expected_gaps.append(f"quality_inventory_missing:{','.join(missing)}")
    if expected_untracked:
        expected_gaps.append(f"quality_inventory_untracked:{','.join(expected_untracked)}")
    assert inventory_gaps == expected_gaps
    assert len(report["files"]) > 20
    inventoried = {entry["path"] for entry in report["files"]}
    for path in (
        "src/openai_responses_proxy/lifecycle/control.py",
        "src/openai_responses_proxy/lifecycle/supervision/watchdog.py",
        "tools/release/metadata.py",
        "tests/quality/repository/test_metadata.py",
        "noxfile.py",
    ):
        assert path in inventoried


def test_quality_policy_has_one_explicit_owner_per_concern() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    tool = pyproject.get("tool", {})

    for path in (
        ".config/checks/ruff/ruff.toml",
        ".config/checks/pytest/pytest.toml",
        ".config/checks/ty/ty.toml",
        ".config/checks/coverage/coverage.toml",
        ".config/checks/coverage/policy.toml",
        ".config/checks/architecture/policy.toml",
        ".config/checks/text-layout/policy.toml",
        ".config/checks/lychee/lychee.toml",
        ".config/checks/gitleaks/gitleaks.toml",
        ".config/checks/deptry/policy.toml",
        ".editorconfig",
    ):
        assert (ROOT / path).is_file(), path

    for duplicate in ("ruff", "pytest", "ty", "coverage", "deptry"):
        assert duplicate not in tool
    repository = tool.get("openai-responses-proxy", {})
    assert "quality" not in repository
    assert sorted(
        path.name for path in ROOT.iterdir() if path.is_file() and path.suffix in {".toml", ".ini"}
    ) == ["pyproject.toml"]

    governance = " ".join(
        (ROOT / "docs/governance/release-and-change-policy.md").read_text(encoding="utf-8").split()
    )
    assert (
        "`.config/checks/pytest/pytest.toml` therefore owns test discovery and warning policy"
        in governance
    )

    ruff = tomllib.loads((ROOT / ".config/checks/ruff/ruff.toml").read_text(encoding="utf-8"))
    assert ruff["lint"]["select"] == ["ALL"]
    assert "preview" not in ruff
    assert "preview" not in ruff["lint"]
    exempt = {
        *ruff["lint"]["ignore"],
        *(rule for rules in ruff["lint"]["per-file-ignores"].values() for rule in rules),
    }
    assert _prefix_selectors(exempt) == set()
    assert ruff["lint"]["pydocstyle"] == {"convention": "google"}
    per_file = ruff["lint"]["per-file-ignores"]
    assert per_file["tests/**"] == [
        "D101",
        "D102",
        "D103",
        "S101",
        "SLF001",
        "PLR2004",
        "S314",
        "S318",
    ]
    assert per_file["tools/release/hooks/*"] == ["INP001"]
    named = {path for path in per_file if not any(char in path for char in "*?[")}
    assert named
    assert all((ROOT / path).is_file() for path in named)
    assert set(per_file) == {"tests/**", "tools/release/hooks/*", *named}
    assert ruff["namespace-packages"] == ["tests"]

    rationale = {
        "risk_model",
        "measurement",
        "false_positive_cost",
        "remediation",
        "review_condition",
    }
    for relative in (
        ".config/checks/architecture/policy.toml",
        ".config/checks/coverage/policy.toml",
        ".config/checks/text-layout/policy.toml",
    ):
        policy = tomllib.loads((ROOT / relative).read_text(encoding="utf-8"))
        assert all(
            isinstance(policy.get(field), str) and policy[field].strip() for field in rationale
        ), relative


def _ruff_rule_codes() -> frozenset[str]:
    """Return every exact rule code that the locked Ruff defines."""
    result = subprocess.run(
        ("ruff", "rule", "--all", "--output-format", "json"),
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=True,
    )
    rules: object = json.loads(result.stdout)
    assert isinstance(rules, list)
    codes = {rule.get("code") for rule in rules if isinstance(rule, dict)}
    return frozenset(code for code in codes if isinstance(code, str) and code)


def _prefix_selectors(codes: set[str]) -> set[str]:
    """Return each exemption that names a prefix family instead of one exact rule."""
    return codes - _ruff_rule_codes()


@pytest.mark.parametrize(("code", "family"), [("PLR09", True), ("D1", True), ("PLR0911", False)])
def test_an_exemption_names_one_exact_rule_never_a_prefix_family(
    code: str, *, family: bool
) -> None:
    assert (_prefix_selectors({code}) == {code}) is family


def test_partial_path_exemption_names_exactly_the_files_that_need_it() -> None:
    ruff = tomllib.loads((ROOT / ".config/checks/ruff/ruff.toml").read_text(encoding="utf-8"))
    exempt = {path for path, rules in ruff["lint"]["per-file-ignores"].items() if "S607" in rules}
    assert not any(char in path for path in exempt for char in "*?[")
    result = subprocess.run(
        (
            "ruff",
            "check",
            "--config",
            str(ROOT / ".config/checks/ruff/ruff.toml"),
            "--config",
            "lint.per-file-ignores = {}",
            "--select",
            "S607",
            "--no-cache",
            "--output-format",
            "json",
            ".",
        ),
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    flagged = {
        PurePath(finding["filename"]).relative_to(ROOT).as_posix()
        for finding in json.loads(result.stdout)
    }
    assert flagged == exempt


@pytest.mark.parametrize("valid", [False, True])
def test_native_ty_enforces_the_declared_boundary_without_mutation(
    tmp_path: Path, *, valid: bool
) -> None:
    source = tmp_path / "probe.py"
    content = f"def answer() -> {'int' if valid else 'str'}:\n    return 42\n"
    source.write_text(content, encoding="utf-8")
    result = subprocess.run(
        (
            "ty",
            "check",
            "--config-file",
            str(ROOT / ".config/checks/ty/ty.toml"),
            "--python-version",
            (ROOT / ".config/ci/python-versions").read_text(encoding="utf-8").splitlines()[0],
            "--python-platform",
            "all",
            "--error-on-warning",
            "--no-progress",
            "--output-format",
            "github",
            str(source),
        ),
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.stderr == ""
    assert result.returncode == int(not valid)
    # ty 0.0.102 split `invalid-return-type` into focused rules; a returned value of the wrong
    # type is `invalid-explicit-return`.
    assert re.findall(r"::error title=ty \(([a-z-]+)\),", result.stdout) == (
        [] if valid else ["invalid-explicit-return"]
    )
    assert source.read_text(encoding="utf-8") == content


def test_editor_defaults_and_text_layout_policy_are_aligned() -> None:
    editor = (ROOT / ".editorconfig").read_text(encoding="utf-8")
    policy = tomllib.loads(
        (ROOT / ".config/checks/text-layout/policy.toml").read_text(encoding="utf-8")
    )

    assert "charset = utf-8" in editor
    assert "end_of_line = lf" in editor
    assert "insert_final_newline = true" in editor
    assert "trim_trailing_whitespace = true" in editor
    assert policy["encoding"] == "utf-8"
    assert policy["line_ending"] == "lf"
    assert policy["insert_final_newline"] is True
    assert policy["trim_trailing_whitespace"] is True


def test_readme_install_path_matches_product_contract() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert set(re.findall(r"\$[A-Za-z_][A-Za-z0-9_]*", readme)) == {"$HOME"}
    assert "openai-responses-proxy-<version>-macos-arm64.tar.gz" in readme
    assert re.search(r"openai-responses-proxy-\d+\.\d+\.\d+-", readme) is None
    assert "Replace `<version>` with the release version you downloaded." in readme
    assert "openai-responses-proxy-macos-arm64.manifest.json" in readme
    assert "SHA256SUMS.sig" in readme
    assert "SSH" in readme
    assert "`allowed_signers` file" in readme
    assert "--port 8801" in readme


def test_python_command_surfaces_use_one_modern_parser() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies = pyproject["project"]["dependencies"]
    assert any(requirement.startswith("cyclopts==") for requirement in dependencies)
    offenders = []
    for root in (ROOT / "src", ROOT / "tools"):
        for path in root.rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            if "import argparse" in source or "from argparse" in source:
                offenders.append(path.relative_to(ROOT).as_posix())
    assert offenders == []


def test_runtime_dependencies_are_exactly_pinned() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies = pyproject["project"]["dependencies"]

    assert all(
        name and separator == "==" and version
        for name, separator, version in (
            requirement.partition("==") for requirement in dependencies
        )
    )


def test_repository_cli_is_quiet_on_success_and_diagnostic_on_failure(
    mocker: MockerFixture, capsys: pytest.CaptureFixture[str]
) -> None:
    mocker.patch.object(repository_audit, "audit", return_value={"ok": True, "gaps": []})
    repository_audit.main()
    assert capsys.readouterr() == ("", "")

    mocker.patch.object(
        repository_audit, "audit", return_value={"ok": False, "gaps": ["invalid_contract"]}
    )
    with pytest.raises(SystemExit):
        repository_audit.main()
    output = capsys.readouterr().out
    assert json.loads(output) == {"ok": False, "gaps": ["invalid_contract"]}
    assert output == '{\n  "gaps": [\n    "invalid_contract"\n  ],\n  "ok": false\n}\n'


def test_ignore_policy_excludes_generated_state_not_authored_configuration(tmp_path: Path) -> None:
    environment = isolated_repository_environment()
    subprocess.run(["git", "init", "-q", str(tmp_path)], env=environment, check=True)
    (tmp_path / ".gitignore").write_bytes((ROOT / ".gitignore").read_bytes())
    generated = (
        ".cache/pytest/cache",
        ".nox/quality/tmp/wheel.whl",
        ".venv/bin/python",
        "node_modules/package/index.js",
        "build/verification/check.json",
        ".coverage",
        ".release-assets/linux-x86_64/archive.tar.gz",
        ".ruff_cache/index",
        "src/package/__pycache__/module.pyc",
        ".serena/project.yml",
        ".code-memory/index",
        ".codebase-memory/graph.db.zst",
    )
    authored = ("tests/fixtures/config.toml", "docs/config.toml", ".config/policy.toml")
    result = subprocess.run(
        ["git", "-C", str(tmp_path), "check-ignore", "--stdin", "-z"],
        input="\0".join((*generated, *authored)).encode() + b"\0",
        env=environment,
        check=False,
        capture_output=True,
    )
    assert result.returncode == 0
    assert set(result.stdout.decode().rstrip("\0").split("\0")) == set(generated)
