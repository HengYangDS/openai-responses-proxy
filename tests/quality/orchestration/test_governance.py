"""Governance graph, formatter and failed-command orchestration."""

from __future__ import annotations

import itertools
import json
import os
import subprocess
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import pytest
from pytest_mock import MockerFixture

from tests.quality.fixtures import ROOT
from tests.quality.fixtures import git
from tools.quality import governance

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


@pytest.mark.parametrize("failure", [OSError("missing"), subprocess.CompletedProcess([], 1)])
def test_governance_failure_stops_before_subsequent_commands(
    failure: OSError | subprocess.CompletedProcess[str],
    mocker: MockerFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mocker.patch.object(governance, "_commands", return_value=(("first",), ("second",)))
    run = mocker.patch.object(governance.subprocess, "run")
    if isinstance(failure, OSError):
        run.side_effect = failure
    else:
        run.return_value = failure
    with pytest.raises(SystemExit) as stopped:
        governance.main(())
    assert stopped.value.code == 1
    assert run.call_count == 1
    assert "first" in capsys.readouterr().err


@pytest.mark.parametrize(
    "policy",
    ['known_first_party = "openai_responses_proxy"\n', "package_module_name_map = []\n"],
)
def test_malformed_dependency_policy_stops_governance(
    policy: str, tmp_path: Path, mocker: MockerFixture
) -> None:
    path = tmp_path / "policy.toml"
    path.write_text(policy, encoding="utf-8")
    mocker.patch.object(governance, "DEPENDENCY_POLICY", path)

    with pytest.raises(governance.GovernanceError, match="dependency policy is malformed"):
        governance._dependency_options()


def test_governance_fix_writes_the_inputs_that_audit_checks(mocker: MockerFixture) -> None:
    mocker.patch.object(
        governance, "_tracked_current", side_effect=[("README.md",), ("pyproject.toml",)]
    )
    inputs = (".config/ci/graph/proof.cue", ".config/ci/peers/github/admission.cue")
    mocker.patch.object(governance, "model_inputs", return_value=inputs)
    run = mocker.patch.object(
        governance.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)
    )

    governance.main(("--fix",))

    assert [tuple(call.args[0]) for call in run.call_args_list] == [
        (
            "npm",
            "exec",
            "--offline",
            "--",
            "prettier",
            "--write",
            "--config",
            ".config/checks/prettier/prettier.toml",
            "--no-editorconfig",
            "--ignore-path",
            os.devnull,
            "README.md",
        ),
        ("taplo", "format", "--config", ".config/checks/taplo/taplo.toml", "pyproject.toml"),
        ("cue", "fmt", "--files", *inputs),
    ]


def test_dependency_and_dead_code_policy_has_one_precise_owner() -> None:
    dependency = tomllib.loads(
        (ROOT / ".config/checks/deptry/policy.toml").read_text(encoding="utf-8")
    )
    assert dependency == {
        "known_first_party": ["openai_responses_proxy"],
        "package_module_name_map": {"pyinstaller": ["PyInstaller"]},
    }
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "deptry" not in pyproject["tool"]

    dead_code = tomllib.loads(
        (ROOT / ".config/checks/vulture/vulture.toml").read_text(encoding="utf-8")
    )["tool"]["vulture"]
    assert dead_code == {"min_confidence": 100, "sort_by_size": True}

    commands = governance._commands()
    assert {command[0]: command for command in commands if command[0] in {"deptry", "vulture"}} == {
        "deptry": (
            "deptry",
            "src/openai_responses_proxy",
            "--config",
            "pyproject.toml",
            "--known-first-party",
            "openai_responses_proxy",
            "--package-module-name-map",
            "pyinstaller=PyInstaller",
            "--no-ansi",
        ),
        "vulture": (
            "vulture",
            "src/openai_responses_proxy",
            "tools",
            "--config",
            ".config/checks/vulture/vulture.toml",
        ),
    }


def test_governance_composition_owns_each_repository_check_once(mocker: MockerFixture) -> None:
    inputs = (".config/ci/graph/proof.cue", ".config/ci/peers/github/admission.cue")
    mocker.patch.object(governance, "model_inputs", return_value=inputs)
    completed = mocker.Mock(returncode=0)
    tracked = mocker.Mock(
        returncode=0,
        stdout=(
            b"H 100644 fixture 0\tREADME.md\0"
            b"H 100644 fixture 0\t.config/mise/config.toml\0"
            b"H 100644 fixture 0\topenspec/changes/archive/old.md\0"
        ),
    )
    run = mocker.patch.object(
        governance.subprocess,
        "run",
        # The two listings of tracked inputs, then every command of the graph, however many.
        side_effect=itertools.chain((tracked, tracked), itertools.repeat(completed)),
    )

    governance.audit()

    commands = [tuple(call.args[0]) for call in run.call_args_list[2:]]
    assert commands == [
        (governance.sys.executable, "-m", "tools.quality.npm_supply"),
        (
            "npm",
            "exec",
            "--offline",
            "--",
            "prettier",
            "--check",
            "--config",
            ".config/checks/prettier/prettier.toml",
            "--no-editorconfig",
            "--ignore-path",
            os.devnull,
            "README.md",
        ),
        (
            "taplo",
            "format",
            "--check",
            "--config",
            ".config/checks/taplo/taplo.toml",
            ".config/mise/config.toml",
        ),
        ("cue", "fmt", "--check", "--files", *inputs),
        ("cue", "vet", *inputs),
        (governance.sys.executable, "-m", "tools.ci.project"),
        (
            "npm",
            "exec",
            "--offline",
            "--",
            "openspec",
            "validate",
            "--all",
            "--strict",
            "--no-interactive",
        ),
        ("mise", "run", "--timeout", "60s", "workflow-check"),
        (
            "deptry",
            "src/openai_responses_proxy",
            "--config",
            "pyproject.toml",
            "--known-first-party",
            "openai_responses_proxy",
            "--package-module-name-map",
            "pyinstaller=PyInstaller",
            "--no-ansi",
        ),
        (
            "vulture",
            "src/openai_responses_proxy",
            "tools",
            "--config",
            ".config/checks/vulture/vulture.toml",
        ),
        (
            "gitleaks",
            "git",
            "--config",
            ".config/checks/gitleaks/gitleaks.toml",
            "--platform",
            "github",
            "--redact",
            "--no-banner",
            "--log-opts=--full-history --exclude=refs/ethos/* --all",
            ".",
        ),
        (
            governance.sys.executable,
            "-m",
            "pytest",
            "-q",
            "--rootdir",
            ".",
            "-c",
            ".config/checks/pytest/pytest.toml",
            "-m",
            "repository_toolchain",
        ),
        ("lychee", "--config", ".config/checks/lychee/lychee.toml", "README.md"),
        (governance.sys.executable, "-m", "tools.release.metadata"),
        (governance.sys.executable, "-m", "tools.quality.release_age"),
        (governance.sys.executable, "-m", "tools.quality.hard_coding"),
        (governance.sys.executable, "-m", "tools.quality.repository"),
    ]


def test_link_policy_selects_the_offline_mode() -> None:
    """Every caller of the link policy checks local links only and sends no network request."""
    policy = tomllib.loads((ROOT / governance.LINK_POLICY).read_text(encoding="utf-8"))
    assert policy["offline"] is True
    assert policy["include_fragments"] == "anchor-only"


def test_structured_text_formatters_have_disjoint_native_ownership() -> None:
    policy = tomllib.loads(
        (ROOT / ".config/checks/responsibilities/policy.toml").read_text(encoding="utf-8")
    )
    concerns = {concern["id"]: concern for concern in policy["concerns"]}

    assert concerns["markdown-yaml-format"] == {
        "id": "markdown-yaml-format",
        "owner": "prettier",
        "scope": "prettier-formatted",
        "session": "governance",
        "configuration": [".config/checks/prettier/prettier.toml"],
        "risk_model": concerns["markdown-yaml-format"]["risk_model"],
        "measurement": concerns["markdown-yaml-format"]["measurement"],
        "false_positive_cost": concerns["markdown-yaml-format"]["false_positive_cost"],
        "remediation": concerns["markdown-yaml-format"]["remediation"],
        "review_condition": concerns["markdown-yaml-format"]["review_condition"],
    }
    assert concerns["toml-format"]["owner"] == "taplo"
    assert concerns["toml-format"]["scope"] == "toml-formatted"
    assert concerns["toml-format"]["configuration"] == [".config/checks/taplo/taplo.toml"]
    assert concerns["cue-format"]["owner"] == "cue"
    assert concerns["cue-format"]["scope"] == "cue-formatted"
    assert concerns["cue-format"]["configuration"] == [
        ".config/ci/graph/proof.cue",
        "tools/ci/project.py",
    ]

    formatter_inputs = (
        set(governance._tracked_current((".md", ".yaml", ".yml"))),
        set(governance._tracked_current((".toml",))),
        set(governance.model_inputs()),
    )
    for index, inputs in enumerate(formatter_inputs):
        assert inputs
        assert all(inputs.isdisjoint(other) for other in formatter_inputs[index + 1 :])


@pytest.mark.repository_toolchain
@pytest.mark.parametrize("indent_size", [4, 8])
@pytest.mark.parametrize("suffix", [".md", ".yaml"])
def test_native_formatter_isolates_editorconfig_and_preserves_check_inputs(
    indent_size: int, suffix: str
) -> None:
    scratch = ROOT / ".nox"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="formatter-input-", dir=scratch) as directory:
        _assert_native_formatter_preserves_inputs(Path(directory), indent_size, suffix)


@pytest.mark.repository_toolchain
def test_native_fix_requires_index_owned_inputs_and_is_idempotent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scratch = ROOT / ".nox"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="formatter-owned-", dir=scratch) as directory:
        root = Path(directory)
        git(root, "init", "-q", "--initial-branch=formatter-fixture")
        for relative in (
            ".config/checks/prettier/prettier.toml",
            ".config/checks/taplo/taplo.toml",
        ):
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / relative).read_bytes())
        (root / "model.cue").write_text("package fixture\n\nvalue: 1\n", encoding="utf-8")
        note = root / "note.md"
        note.write_text("# Owned input\n\n\nA paragraph.\n", encoding="utf-8")
        git(root, "add", ".config", "model.cue")
        monkeypatch.setattr(governance, "ROOT", root)
        monkeypatch.setattr(governance, "model_inputs", lambda: ("model.cue",))
        before = note.read_bytes()
        with pytest.raises(governance.GovernanceError, match=r"formatter_input_untracked:note\.md"):
            governance.fix()
        assert note.read_bytes() == before
        git(root, "add", "note.md")
        markdown = governance._tracked_current((".md", ".yaml", ".yml"))
        toml = governance._tracked_current((".toml",))
        commands = governance._formatter_commands(markdown, toml, write=False)
        with pytest.raises(governance.GovernanceError):
            governance._run(commands)
        assert note.read_bytes() == before
        governance.fix()
        canonical = note.read_bytes()
        assert canonical == b"# Owned input\n\nA paragraph.\n"
        governance.fix()
        governance._run(commands)
        assert note.read_bytes() == canonical


def _assert_native_formatter_preserves_inputs(
    tmp_path: Path, indent_size: int, suffix: str
) -> None:
    editorconfig = tmp_path / ".editorconfig"
    editorconfig_source = (
        f"root = true\n\n[*]\nindent_style = space\nindent_size = {indent_size}\n"
        "end_of_line = crlf\n"
    )
    editorconfig.write_text(editorconfig_source, encoding="utf-8")
    metadata = "relations:\n    part_of: ../README.md\n"
    body = "# Native formatting\n\nA wrapped paragraph\nkeeps its lines.\n\n- One\n- Two\n"
    original = f"---\n{metadata}---\n\n{body}" if suffix == ".md" else metadata
    canonical_metadata = "relations:\n  part_of: ../README.md\n"
    canonical = (
        f"---\n{canonical_metadata}---\n\n{body}" if suffix == ".md" else canonical_metadata
    ).encode()
    document = tmp_path / f"native-format{suffix}"
    document.write_text(original, encoding="utf-8")

    for write, expected_status in [(False, 1), (True, 0), (True, 0), (False, 0)]:
        before = document.read_bytes()
        command = governance._formatter_commands((str(document),), (), write=write)[0]
        result = subprocess.run(
            command,
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=30,
        )
        assert result.returncode == expected_status, result.stdout + result.stderr
        assert document.read_bytes() == (canonical if write else before)
    assert document.read_bytes() == canonical
    assert editorconfig.read_text(encoding="utf-8") == editorconfig_source


@pytest.mark.repository_toolchain
@pytest.mark.parametrize(
    ("suffix", "source"),
    [
        (".md", "- One\n    - Nested\n"),
        (".yaml", "values:\n    - one\n"),
        (".toml", 'values = [\n    "one",\n]\n'),
    ],
)
def test_editor_indentation_matches_original_formatter(suffix: str, source: str) -> None:
    scratch = ROOT / ".nox"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="editor-input-", dir=scratch) as directory:
        document = Path(directory) / f"native-indent{suffix}"
        document.write_text(source, encoding="utf-8")
        editor = subprocess.run(
            (
                "node",
                "--input-type=module",
                "--eval",
                (
                    'import prettier from "prettier"; '
                    "console.log(JSON.stringify(await prettier.resolveConfig("
                    "process.argv[1], {editorconfig:true})))"
                ),
                str(document),
            ),
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
            timeout=30,
        )
        commands = governance._formatter_commands(
            (str(document),) if suffix != ".toml" else (),
            (str(document),) if suffix == ".toml" else (),
            write=True,
        )
        subprocess.run(
            commands[int(suffix == ".toml")],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
            timeout=30,
        )
        indentation = next(
            len(line) - len(line.lstrip())
            for line in document.read_text(encoding="utf-8").splitlines()
            if line.startswith(" ")
        )
        assert json.loads(editor.stdout)["tabWidth"] == indentation
