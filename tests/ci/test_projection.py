"""Actual CUE journeys for the shared CI graph and its tracked projections."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal

import pytest
import yaml

from tools.ci import project

if TYPE_CHECKING:
    from pytest_mock import MockerFixture

MODEL = """package ci
import "strings"
#RuntimeMatrix: python: ["3.12", "3.13", "3.14"]
#PythonVersions: strings.Join(#RuntimeMatrix.python, "\\n")
#ReleaseRuntime: {
python: "3.14.7"
linuxImage: "python:" + python + "-bookworm@sha256:" + strings.Repeat("a", 64)
}
#VerificationJobs: quality: session: "quality"
#RetainedSteps: ""
"""


def _release_literal(release: str) -> str:
    """Require the bare release exactly once in the model; return its file and line."""
    bare = re.compile(rf"(?<![\d.]){re.escape(release)}(?![\d.])")
    found = [
        f"{Path(path).relative_to(project.ROOT).as_posix()}:{number}"
        for path in project.model_inputs()
        for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1)
        for _occurrence in bare.finditer(line)
    ]
    assert len(found) == 1, f"release literals: {found}"
    return found[0]


@pytest.mark.repository_toolchain
def test_native_cue_projects_one_matrix_and_refuses_drift_without_mutation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project.ROOT
    for relative in (
        ".config/mise/config.toml",
        ".config/mise/mise.lock",
        ".config/miserc.toml",
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / relative).read_bytes())
    model_root = tmp_path / ".config/ci"
    model = model_root / "graph/proof.cue"
    model.parent.mkdir(parents=True)
    model.write_text(MODEL, encoding="utf-8")
    for peer, expression in (("gitlab", "gitlab"), ("github", "githubVerify")):
        path = model_root / "peers" / peer / "verification.cue"
        path.parent.mkdir(parents=True)
        path.write_text(
            "package ci\n"
            f"{expression}: {{\nversions: #RuntimeMatrix.python\n"
            'quality: "nox -s " + #VerificationJobs.quality.session\n}\n',
            encoding="utf-8",
        )
    admission = model_root / "peers/github/admission.cue"
    admission.write_text(
        "package ci\ngithubAdmission: versions: #RuntimeMatrix.python\n", encoding="utf-8"
    )
    foreign = tmp_path / "operator.txt"
    foreign.write_bytes(b"preserve this independent file\n")
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "MODEL", model_root)
    monkeypatch.setattr(
        project,
        "PROJECTIONS",
        tuple(
            project.Projection(
                tmp_path / item.path.relative_to(root), item.expression, item.output_format
            )
            for item in project.PROJECTIONS
        ),
    )

    project.main(("--write",))
    versions = tmp_path / ".config/ci/python-versions"
    assert versions.read_bytes() == b"3.12\n3.13\n3.14\n"
    assert (tmp_path / ".config/mise/python-release").read_bytes() == b"3.14.7\n"
    assert (tmp_path / ".config/ci/linux-release-image").read_bytes() == (
        f"python:3.14.7-bookworm@sha256:{'a' * 64}\n".encode()
    )
    before = {item.path: item.path.read_bytes() for item in project.PROJECTIONS}
    project.main(())
    model.write_text(
        MODEL.replace(', "3.14"', "").replace('session: "quality"', 'session: "quick"'),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit, match=r"projection drift: .*\.config/ci/python-versions"):
        project.main(())
    assert {path: path.read_bytes() for path in before} == before

    project.main(("--write",))
    assert versions.read_bytes() == b"3.12\n3.13\n"
    for item in project.PROJECTIONS:
        if item.path.suffix == ".yml":
            projection = yaml.safe_load(item.path.read_bytes())
            assert projection["versions"] == ["3.12", "3.13"]
            if item.expression != "githubAdmission":
                assert projection["quality"] == "nox -s quick"
    accepted = {item.path: item.path.read_bytes() for item in project.PROJECTIONS}
    project.main(("--write",))
    project.main(())
    assert {path: path.read_bytes() for path in accepted} == accepted
    assert foreign.read_bytes() == b"preserve this independent file\n"


@pytest.mark.repository_toolchain
def test_production_graph_changes_reach_both_peer_commands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project.ROOT
    for relative in (
        ".config/mise/config.toml",
        ".config/mise/mise.lock",
        ".config/miserc.toml",
        *(str(Path(path).relative_to(root)) for path in project.model_inputs()),
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / relative).read_bytes())
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "MODEL", tmp_path / ".config/ci")
    monkeypatch.setattr(
        project,
        "PROJECTIONS",
        tuple(
            project.Projection(
                tmp_path / item.path.relative_to(root), item.expression, item.output_format
            )
            for item in project.PROJECTIONS
        ),
    )
    project.main(("--write",))
    before = {item.path: item.path.read_bytes() for item in project.PROJECTIONS}
    assert before == {
        item.path: (root / item.path.relative_to(tmp_path)).read_bytes()
        for item in project.PROJECTIONS
    }
    model = tmp_path / ".config/ci/graph/proof.cue"
    model.write_text(model.read_text().replace('"quality"', '"quick"'), encoding="utf-8")
    assert project.reconcile(write=False) == (".gitlab-ci.yml", ".github/workflows/verify.yml")
    assert {path: path.read_bytes() for path in before} == before
    project.main(("--write",))
    github = yaml.safe_load((tmp_path / ".github/workflows/verify.yml").read_bytes())
    gitlab = yaml.safe_load((tmp_path / ".gitlab-ci.yml").read_bytes())
    assert any(
        "nox -s quick" in step.get("run", "") for step in github["jobs"]["python-quality"]["steps"]
    )
    for suffix in ("", "-accepted"):
        assert any(
            "nox -s quick" in command
            for command in gitlab[f"verify-python-quality{suffix}"]["script"]
        )
    assert project.reconcile(write=False) == ()


@pytest.mark.repository_toolchain
def test_gitlab_macos_runners_come_from_the_platform_declaration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A changed declaration moves GitLab's macOS jobs alone: no adapter names their tags."""
    root = project.ROOT
    for relative in (
        ".config/mise/config.toml",
        ".config/mise/mise.lock",
        ".config/miserc.toml",
        *(str(Path(path).relative_to(root)) for path in project.model_inputs()),
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / relative).read_bytes())
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "MODEL", tmp_path / ".config/ci")
    declared = yaml.safe_load(project.render("#Platforms.macos.gitlab"))
    before = yaml.safe_load(project.render("gitlab"))
    moved = {role: [f"{tag}-moved" for tag in tags] for role, tags in declared.items()}
    declaration = tmp_path / ".config/ci/graph/platforms.cue"
    text = declaration.read_text(encoding="utf-8")
    for role, tags in declared.items():
        value = "[" + ", ".join(f'"{tag}"' for tag in tags) + "]"
        moved_value = "[" + ", ".join(f'"{tag}"' for tag in moved[role]) + "]"
        # The formatter may align the value, so the field matches with any space after its colon,
        # and never as the tail of a longer name.
        field = re.compile(rf"(?<![\w\"]){re.escape(role)}:\s*{re.escape(value)}")
        assert len(field.findall(text)) == 1, field.pattern
        replacement = f"{role}: {moved_value}"
        text = field.sub(lambda _match, replacement=replacement: replacement, text)
    declaration.write_text(text, encoding="utf-8")

    after = yaml.safe_load(project.render("gitlab"))

    jobs = {"review": "verify-python-macos", "protected": "verify-python-macos-accepted"}
    assert {role: after[name]["tags"] for role, name in jobs.items()} == moved
    for name in set(before) - set(jobs.values()):
        assert after[name] == before[name], name


@pytest.mark.repository_toolchain
def test_native_cue_ignores_an_inherited_config_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISE_CONFIG_FILE", str(tmp_path / "foreign.toml"))
    value = project.render('strings.Join(#RuntimeMatrix.python, "\\n")', "text")
    assert value == (project.ROOT / ".config/ci/python-versions").read_bytes()


@pytest.mark.parametrize("initial", [None, b"stale\n", b"current\n"])
def test_ci_projection_checks_then_restores_only_owned_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, initial: bytes | None
) -> None:
    path = tmp_path / "nested" / "workflow.yml"
    foreign = tmp_path / "notes.txt"
    foreign.write_bytes(b"user owned\n")
    if initial is not None:
        path.parent.mkdir()
        path.write_bytes(initial)
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "PROJECTIONS", (project.Projection(path, "workflow"),))
    monkeypatch.setattr(project, "render", lambda _expression, _format: b"current\n")

    if initial == b"current\n":
        project.main(())
    else:
        with pytest.raises(SystemExit, match=re.escape("projection drift: nested/workflow.yml")):
            project.main(())
    assert (path.read_bytes() if path.exists() else None) == initial
    project.main(("--write",))
    assert path.read_bytes() == b"current\n"
    project.main(())
    assert foreign.read_bytes() == b"user owned\n"
    assert {p.relative_to(tmp_path) for p in tmp_path.rglob("*")} == {
        Path("notes.txt"),
        Path("nested"),
        Path("nested/workflow.yml"),
    }


@pytest.mark.parametrize("output_format", ["yaml", "text"])
def test_ci_projection_renderer_binds_the_locked_repository(
    mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch, output_format: Literal["yaml", "text"]
) -> None:
    monkeypatch.setenv("MISE_CONFIG_FILE", "/foreign/config.toml")
    command = mocker.patch.object(
        project.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"yaml\n")
    )

    assert project.render("workflow", output_format) == b"yaml\n"

    args = command.call_args.args[0]
    assert args[:5] == ("mise", "exec", "--locked", "--", "cue")
    assert args[5:] == (
        "export",
        *project.model_inputs(),
        "--expression",
        "workflow",
        "--out",
        output_format,
    )
    assert command.call_args.kwargs["check"] is True
    assert command.call_args.kwargs["cwd"] == project.ROOT
    assert "MISE_CONFIG_FILE" not in command.call_args.kwargs["env"]
    assert command.call_args.kwargs["stdin"] == subprocess.DEVNULL
    command.side_effect = subprocess.CalledProcessError(1, args)
    with pytest.raises(subprocess.CalledProcessError):
        project.render("workflow")


@pytest.mark.repository_toolchain
def test_native_release_projections_share_one_cue_owner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project.ROOT
    for relative in (
        ".config/mise/config.toml",
        ".config/mise/mise.lock",
        ".config/miserc.toml",
        *(str(Path(path).relative_to(root)) for path in project.model_inputs()),
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / relative).read_bytes())
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "MODEL", tmp_path / ".config/ci")
    monkeypatch.setattr(
        project,
        "PROJECTIONS",
        tuple(
            project.Projection(
                tmp_path / item.path.relative_to(root), item.expression, item.output_format
            )
            for item in project.PROJECTIONS
        ),
    )
    project.main(("--write",))
    before = {item.path: item.path.read_bytes() for item in project.PROJECTIONS}
    release = (tmp_path / ".config/mise/python-release").read_text().strip()
    major, minor, patch = release.split(".")
    successor = f"{major}.{minor}.{int(patch) + 1}"
    model = tmp_path / ".config/ci/graph/toolchains.cue"
    source = model.read_text()
    # The image reference is the model's only release literal; the Python patch is read from it.
    assert _release_literal(release).startswith(".config/ci/graph/toolchains.cue:")
    updated, count = re.subn(
        rf'(linuxImage:\s+"python:){re.escape(release)}-', rf"\g<1>{successor}-", source
    )
    assert count == 1
    model.write_text(updated)
    assert set(project.reconcile(write=False)) == {
        ".config/mise/python-release",
        ".config/ci/linux-release-image",
    }
    assert {path: path.read_bytes() for path in before} == before
    project.main(("--write",))
    assert (tmp_path / ".config/mise/python-release").read_bytes() == f"{successor}\n".encode()
    image = (tmp_path / ".config/ci/linux-release-image").read_text()
    assert image.startswith(f"python:{successor}-")
    accepted = {item.path: item.path.read_bytes() for item in project.PROJECTIONS}
    project.main(("--write",))
    assert project.reconcile(write=False) == ()
    assert {path: path.read_bytes() for path in accepted} == accepted


@pytest.mark.parametrize(
    ("relative", "addition"),
    [
        (".config/ci/graph/toolchains.cue", '#ReleaseRuntime: slimImage: "python:{}-slim"'),
        (".config/ci/peers/github/workflow.cue", '#SecondRelease: "{}"'),
    ],
)
def test_a_second_release_literal_anywhere_in_the_model_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, relative: str, addition: str
) -> None:
    root = project.ROOT
    release = (root / ".config/mise/python-release").read_text(encoding="utf-8").strip()
    assert _release_literal(release).startswith(".config/ci/graph/toolchains.cue:")
    for path in project.model_inputs():
        target = tmp_path / Path(path).relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(path).read_bytes())
    monkeypatch.setattr(project, "ROOT", tmp_path)
    monkeypatch.setattr(project, "MODEL", tmp_path / ".config/ci")
    assert _release_literal(release).startswith(".config/ci/graph/toolchains.cue:")
    with (tmp_path / relative).open("a", encoding="utf-8") as model:
        model.write(f"\n{addition.format(release)}\n")

    with pytest.raises(
        AssertionError, match=rf"release literals: \[.*, '{re.escape(relative)}:\d+'\]"
    ):
        _release_literal(release)
