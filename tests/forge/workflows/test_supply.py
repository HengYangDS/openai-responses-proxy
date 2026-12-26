"""Locked runner and repository-tool supply in each Forge projection."""

import json
import re
import subprocess
import tomllib
from typing import TYPE_CHECKING

import pytest
import yaml

from tests.forge.workflows.fixtures import _load_yaml
from tests.forge.workflows.fixtures import _mapping
from tests.forge.workflows.fixtures import _prerequisite_command
from tests.forge.workflows.fixtures import _sequence
from tests.forge.workflows.fixtures import _string
from tests.quality.fixtures import ROOT
from tools.ci.project import render

if TYPE_CHECKING:
    from pathlib import Path


def test_uv_consumers_share_the_integrity_locked_version() -> None:
    toolchain = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())
    lock = tomllib.loads((ROOT / ".config/mise/mise.lock").read_text())
    uv_config = tomllib.loads((ROOT / ".config/mise/uv.toml").read_text())
    version = toolchain["tools"]["uv"]
    (locked,) = lock["tools"]["uv"]
    assert locked["version"] == version
    assert locked["specifiers"] == [version]
    assert uv_config["required-version"] == f"=={version}"
    for name, platform in locked.items():
        if not name.startswith("platforms."):
            continue
        assert f"/releases/download/{version}/" in platform["url"]
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", platform["checksum"])
        assert platform["provenance"] == "github-attestations"


def test_each_lock_holds_only_the_platforms_that_its_tool_declares() -> None:
    """Mise's and uv's own settings name the platforms that their locks hold."""
    settings = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())["settings"]
    lock = tomllib.loads((ROOT / ".config/mise/mise.lock").read_text())
    declared = set(settings["lockfile_platforms"])
    locked = {
        name.removeprefix("platforms.")
        for entries in lock["tools"].values()
        for entry in entries
        for name in entry
        if name.startswith("platforms.")
    }
    assert locked == declared
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    uv_lock = tomllib.loads((ROOT / "uv.lock").read_text())
    assert len(uv_lock["supported-markers"]) == len(project["tool"]["uv"]["environments"])
    assert uv_lock["resolution-markers"] == uv_lock["supported-markers"]


@pytest.mark.repository_toolchain
def test_github_actions_consume_one_immutable_toolchain_catalog() -> None:
    """Keep action identity and revision in one CUE-owned declaration."""
    catalog = [
        _string(value)
        for value in _mapping(yaml.safe_load(render("#Toolchains.githubActions"))).values()
    ]
    assert catalog
    assert all(re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", action) for action in catalog)
    assert len({action.split("@", 1)[0] for action in catalog}) == len(catalog)
    jobs = _mapping(_load_yaml(ROOT / ".github/workflows/verify.yml")["jobs"])
    projected = {
        _string(step["uses"])
        for job in jobs.values()
        for raw_step in _sequence(_mapping(job)["steps"])
        if "uses" in (step := _mapping(raw_step))
    }
    assert projected == set(catalog)


def test_node_repository_tools_have_one_locked_owner() -> None:
    """Install Node tools from the repository lock with the npm that Mise selects and locks."""
    package = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    dev_dependencies = package["packages"][""]["devDependencies"]
    manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert dev_dependencies == manifest["devDependencies"]
    assert set(dev_dependencies) == {"@fission-ai/openspec", "prettier"}
    for name, version in dev_dependencies.items():
        assert re.fullmatch(r"\d+\.\d+\.\d+", version)
        assert package["packages"][f"node_modules/{name}"]["version"] == version

    # The package manager itself is the one tool of Mise's npm backend, under its own name.
    mise = tomllib.loads((ROOT / ".config/mise/config.toml").read_text(encoding="utf-8"))
    aliases = mise.get("tool_alias", {})
    backends = {name: aliases.get(name, name) for name in mise["tools"]}
    assert [name for name, backend in backends.items() if backend.startswith("npm:")] == ["npm"]
    assert backends["npm"] == "npm:npm"
    version = mise["tools"]["npm"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    lock = tomllib.loads((ROOT / ".config/mise/mise.lock").read_text(encoding="utf-8"))
    (locked,) = lock["tools"]["npm"]
    assert (locked["backend"], locked["version"]) == ("npm:npm", version)
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", locked["aube"]["digest"])

    # Mise's lock folder holds exactly the locks that mise.lock names: a version left behind
    # by an update is refused as well as a missing one.
    named = {
        entry["aube"]["path"]
        for entries in lock["tools"].values()
        for entry in entries
        if "aube" in entry
    }
    held = {
        folder.relative_to(ROOT / ".config/mise").as_posix()
        for folder in (ROOT / ".config/mise/locks").glob("*/*")
        if folder.is_dir()
    }
    assert held == named


_MISE_ACTION = "jdx/mise-action@"


def _runs_npm(line: str) -> bool:
    """Whether a shell line starts npm, directly or through `mise exec`."""
    return re.match(r"\s*npm\s", line) is not None or " -- npm " in line


def _mise_selects_npm(*environments: object) -> bool:
    """Whether no environment leaves npm out of the tools that Mise provides."""
    for environment in environments:
        if not isinstance(environment, dict):
            continue
        enabled = environment.get("MISE_ENABLE_TOOLS")
        if enabled is not None and "npm" not in str(enabled).split(","):
            return False
        if "npm" in str(environment.get("MISE_DISABLE_TOOLS", "")).split(","):
            return False
    return True


def test_every_github_job_that_runs_npm_runs_the_selected_one() -> None:
    """Select jobs by what they run, and require Mise's npm before the first npm command."""
    selected = 0
    for workflow in (".github/workflows/verify.yml", ".github/workflows/admission.yml"):
        document = _mapping(_load_yaml(ROOT / workflow))
        for name, raw in _mapping(document["jobs"]).items():
            job = _mapping(raw)
            steps = tuple(_mapping(step) for step in _sequence(job.get("steps", [])))
            npm = [
                index
                for index, step in enumerate(steps)
                if any(_runs_npm(line) for line in str(step.get("run", "")).splitlines())
            ]
            if not npm:
                continue
            selected += 1
            uses = [str(step.get("uses", "")) for step in steps]
            mise = [index for index, used in enumerate(uses) if used.startswith(_MISE_ACTION)]
            assert mise, name
            assert mise[0] < npm[0], name
            options = _mapping(steps[mise[0]]["with"])
            assert str(options["install"]).lower() == "true", name
            assert "npm" in str(options.get("install_args", "npm")).split(), name
            assert not any(used.startswith("actions/setup-node@") for used in uses), name
            environments = (
                document.get("env"),
                job.get("env"),
                *(step.get("env") for step in steps),
            )
            assert _mise_selects_npm(*environments), name
    assert selected


def test_github_python_quality_installs_its_declared_projection_toolchain() -> None:
    """Provision every repository-locked tool consumed by the quality owner."""
    jobs = _mapping(_load_yaml(ROOT / ".github/workflows/verify.yml")["jobs"])
    quality = _mapping(jobs["python-quality"])
    steps = tuple(_mapping(step) for step in _sequence(quality["steps"]))
    mise = next(step for step in steps if str(step.get("uses", "")).startswith("jdx/mise-action@"))

    assert re.fullmatch(r"jdx/mise-action@[0-9a-f]{40}", _string(mise["uses"]))
    mise_actions = {
        str(step["uses"])
        for job in jobs.values()
        for raw_step in _sequence(_mapping(job)["steps"])
        if str((step := _mapping(raw_step)).get("uses", "")).startswith("jdx/mise-action@")
    }
    assert mise_actions == {mise["uses"]}
    assert set(_mapping(mise["with"])) == {"version", "install", "cache"}
    assert _mapping(mise["with"])["install"] == "true"
    assert _mapping(mise["with"])["cache"] == "true"


ETHOS = "github:HengYangDS/ethos"
ETHOS_RUN = "mise exec --locked -- ethos "
# The release's archive for each lock platform; a musl row runs the glibc archive.
ETHOS_ARCHIVES = {
    "linux-arm64": "linux-arm64",
    "linux-arm64-musl": "linux-arm64",
    "linux-x64": "linux-x64",
    "linux-x64-musl": "linux-x64",
    "macos-arm64": "macos-arm64",
}
MISE_LOCK = ".config/mise/mise.lock"
MISE_INSTALLS = ".cache/mise/data/"


def test_ethos_release_is_pinned_once_and_locked_with_its_attestations() -> None:
    """One exact ETHOS release is pinned in ETHOS's own form and locked with attested archives."""
    toolchain = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())
    lock = tomllib.loads((ROOT / MISE_LOCK).read_text())
    version = toolchain["tools"][ETHOS]
    assert isinstance(version, str)
    assert re.fullmatch(r"\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?", version)
    assert not [name for name in toolchain["tools"] if name.endswith(":ethos")]
    assert toolchain["settings"]["locked_verify_provenance"] is True
    (locked,) = lock["tools"][ETHOS]
    assert locked["version"] == version
    platforms = {
        name.removeprefix("platforms."): entry
        for name, entry in locked.items()
        if name.startswith("platforms.")
    }
    assert set(platforms) == set(toolchain["settings"]["lockfile_platforms"])
    assert set(platforms) == set(ETHOS_ARCHIVES)
    release = f"https://github.com/HengYangDS/ethos/releases/download/v{version}"
    for platform, entry in platforms.items():
        assert entry["url"] == f"{release}/ethos-{version}-{ETHOS_ARCHIVES[platform]}.tar.gz"
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", entry["checksum"])
        assert entry["provenance"] == "github-attestations"
    for platform, archive in ETHOS_ARCHIVES.items():
        assert platforms[platform]["checksum"] == platforms[archive]["checksum"]


def test_commit_admission_runs_the_locked_ethos_release_on_the_github_peer() -> None:
    """The GitHub peer installs the pinned ETHOS through Mise, then admits with it."""
    github = _mapping(_load_yaml(ROOT / ".github/workflows/verify.yml")["jobs"])
    job = _mapping(github["commit-admission"])
    environment = _mapping(job["env"])
    assert environment == {
        "ETHOS_COMMIT_ALLOWED_SIGNERS": "${{ vars.ETHOS_COMMIT_ALLOWED_SIGNERS }}",
        "MISE_ENABLE_TOOLS": ETHOS,
    }
    steps = tuple(_mapping(step) for step in _sequence(job["steps"]))
    uses = [_string(step.get("uses", "")).split("@", 1)[0] for step in steps]
    assert "astral-sh/setup-uv" not in uses
    mise = steps[uses.index("jdx/mise-action")]
    options = _mapping(mise["with"])
    assert options == {
        "version": "2026.12.18",
        "install": "true",
        "cache": "true",
        "install_args": ETHOS,
    }
    commands = [_string(step["run"]) for step in steps if "run" in step]
    preflight, provide, bind, admit = commands
    assert preflight.startswith("test ")
    assert "ETHOS_COMMIT_ALLOWED_SIGNERS" in preflight
    assert provide == _prerequisite_command()
    order = [step.get("run", step.get("uses")) for step in steps]
    assert order.index(preflight) < uses.index("actions/checkout") < steps.index(mise)
    assert steps.index(mise) < order.index(provide)
    assert bind == f"{ETHOS_RUN}hook bind-trust --apply --root . --json"
    assert admit.startswith(f"{ETHOS_RUN}hook commit-range ")


ETHOS_JOBS = frozenset({"commit-admission", "repository-proof"})


def test_only_proof_jobs_install_ethos() -> None:
    """Every other Mise job enables a declared tool set without ETHOS, so none downloads it."""
    tools = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())["tools"].keys()
    enabled: dict[str, str] = {}
    for workflow in (".github/workflows/verify.yml", ".github/workflows/admission.yml"):
        for name, raw in _mapping(_load_yaml(ROOT / workflow)["jobs"]).items():
            job = _mapping(raw)
            steps = tuple(_mapping(step) for step in _sequence(job.get("steps", [])))
            for step in steps:
                assert "MISE_ENABLE_TOOLS" not in _mapping(step.get("env", {})), name
                if _string(step.get("uses", "")).startswith(_MISE_ACTION):
                    arguments = _string(_mapping(step["with"]).get("install_args", ""))
                    assert (ETHOS in arguments.split()) == (name in ETHOS_JOBS), name
            if any("mise " in _string(step.get("run", "")) for step in steps) or any(
                _string(step.get("uses", "")).startswith(_MISE_ACTION) for step in steps
            ):
                enabled[name] = _string(_mapping(job.get("env", {})).get("MISE_ENABLE_TOOLS", ""))
    assert len(enabled) >= 4
    for name, selection in enabled.items():
        selected = set(selection.split(","))
        assert selected <= tools, name
        assert (ETHOS in selected) == (name in ETHOS_JOBS), name


@pytest.mark.repository_toolchain
@pytest.mark.parametrize(
    ("trust", "expected_exit"),
    [
        (None, 1),
        ("", 1),
        (" \t\n", 1),
        ("\r\n", 1),
        ("public-trust-fixture", 0),
        (" \tpublic-trust-fixture\r\n", 0),
        ("$(unavailable-command)", 0),
    ],
)
def test_commit_trust_presence_precedes_supply_commands(
    tmp_path: Path,
    trust: str | None,
    expected_exit: int,
) -> None:
    workflow = _mapping(yaml.safe_load(render("githubVerify.jobs")))
    job = _mapping(workflow["commit-admission"])
    steps = tuple(_mapping(step) for step in _sequence(job["steps"]))
    commands = [_string(step["run"]) for step in steps if "run" in step]
    environment = {"PATH": "", "HOME": str(tmp_path), "LC_ALL": "C"}
    if trust is not None:
        environment["ETHOS_COMMIT_ALLOWED_SIGNERS"] = trust
    # Empty PATH traps any attempted supply command; nonempty input only proves presence.
    result = subprocess.run(
        ("/bin/sh", "-eu", "-c", commands[0] if expected_exit == 0 else "\n".join(commands)),
        cwd=tmp_path,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="locale",
        check=False,
        timeout=10,
    )
    assert result.returncode == expected_exit, result.stderr
    assert not tuple(tmp_path.iterdir())
    assert not result.stdout
    assert not result.stderr


@pytest.mark.repository_toolchain
def test_commit_trust_preflight_uses_one_native_command() -> None:
    command = _string(yaml.safe_load(render("#CommitTrustPreflight")))
    assert command.startswith("test ")
    assert "\n" not in command
    assert "ETHOS_COMMIT_ALLOWED_SIGNERS" in command
