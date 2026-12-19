"""Provider-neutral release publication command contracts."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from tools.release.publication import __main__ as commands
from tools.release.publication.github import observe as github_observer
from tools.release.publication.github import publish as github

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


def test_github_command_dispatches_verified_inputs_without_secret_arguments(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    adapter = mocker.patch.object(github, "publish", return_value="created")
    mocker.patch.dict(
        commands.os.environ,
        {
            "OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST": "tag trust",
            "RELEASE_ASSET_TRUST": "asset trust",
        },
        clear=True,
    )

    commands.main(
        (
            "github",
            "--repository",
            "team/proxy",
            "--tag",
            "v1.2.3",
            "--commit-oid",
            "a" * 40,
            "--assets",
            str(tmp_path / "assets"),
            "--workspace",
            str(tmp_path / "workspace"),
            "--checkout",
            str(tmp_path),
        )
    )

    adapter.assert_called_once_with(
        repository="team/proxy",
        tag="v1.2.3",
        commit_oid="a" * 40,
        checkout=tmp_path,
        tag_trust="tag trust",
        asset_trust="asset trust",
        source=tmp_path / "assets",
        workspace=tmp_path / "workspace",
    )


def test_publication_commands_share_one_semantic_entrypoint(
    capsys: pytest.CaptureFixture[str],
) -> None:
    commands.main(("--help",))
    help_text = capsys.readouterr().out
    assert f"python -m {commands.__package__}" in help_text
    listed = {
        match.group(1)
        for line in help_text.splitlines()
        for match in (re.match(r"│ ([a-z][a-z-]*)\s", line),)
        if match
    }
    assert listed == {"bundle", "github", "predecessor", "verify"}


def test_github_predecessor_cli_projects_the_exact_tag_to_github_environment(
    *, mocker: MockerFixture, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """Project the exact tag without depending on the runner's command shell."""
    resolve = mocker.patch.object(github_observer, "published_predecessor", return_value="v3.1.0")
    environment = tmp_path / "github-environment"

    commands.main(
        (
            "predecessor",
            "--repository",
            "owner/repo",
            "--candidate-version",
            "3.1.2",
            "--github-environment",
            str(environment),
        )
    )

    resolve.assert_called_once_with(repository="owner/repo", version="3.1.2")
    assert capsys.readouterr().out == "v3.1.0\n"
    assert environment.read_text(encoding="utf-8") == (
        "OPENAI_RESPONSES_PROXY_PREVIOUS_RELEASE_TAG=v3.1.0\n"
    )


def test_github_predecessor_cli_accepts_the_release_tag_as_identity(
    *, mocker: MockerFixture, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """Derive the candidate version without runner-shell command substitution."""
    resolve = mocker.patch.object(github_observer, "published_predecessor", return_value="v3.1.0")
    environment = tmp_path / "github-environment"

    commands.main(
        (
            "predecessor",
            "--repository",
            "owner/repo",
            "--candidate-tag",
            "v3.1.2",
            "--github-environment",
            str(environment),
        )
    )

    resolve.assert_called_once_with(repository="owner/repo", version="3.1.2")
    assert capsys.readouterr().out == "v3.1.0\n"
    assert environment.read_text(encoding="utf-8") == (
        "OPENAI_RESPONSES_PROXY_PREVIOUS_RELEASE_TAG=v3.1.0\n"
    )


def test_github_predecessor_cli_reads_the_candidate_source_identity(
    *, mocker: MockerFixture, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    resolve = mocker.patch.object(github_observer, "published_predecessor", return_value="v5.0.5")
    source = tmp_path / "candidate source"
    source.mkdir()
    (source / "VERSION").write_text("5.0.6\n", encoding="utf-8")
    environment = tmp_path / "github-environment"

    commands.main(
        (
            "predecessor",
            "--repository",
            "owner/repo",
            "--candidate-source",
            str(source),
            "--github-environment",
            str(environment),
        )
    )

    resolve.assert_called_once_with(repository="owner/repo", version="5.0.6")
    assert capsys.readouterr().out == "v5.0.5\n"
    assert environment.read_text(encoding="utf-8") == (
        "OPENAI_RESPONSES_PROXY_PREVIOUS_RELEASE_TAG=v5.0.5\n"
    )


@pytest.mark.parametrize("version", [None, "latest"])
def test_github_predecessor_cli_refuses_unproved_source_before_remote_lookup(
    tmp_path: Path, mocker: MockerFixture, version: str | None
) -> None:
    resolve = mocker.patch.object(github_observer, "published_predecessor")
    source = tmp_path / "source"
    source.mkdir()
    if version is not None:
        (source / "VERSION").write_text(version, encoding="utf-8")

    with pytest.raises(SystemExit):
        commands.main(
            (
                "predecessor",
                "--repository",
                "owner/repo",
                "--candidate-source",
                str(source),
                "--github-environment",
                str(tmp_path / "github-environment"),
            )
        )

    resolve.assert_not_called()
    assert not (tmp_path / "github-environment").exists()


def test_bundle_command_reads_release_trust_only_from_the_environment(
    tmp_path: Path, mocker: MockerFixture, capsys: pytest.CaptureFixture[str]
) -> None:
    acquire = mocker.patch.object(
        github_observer, "acquire_bundle", return_value={"SHA256SUMS": "1", "SHA256SUMS.sig": "2"}
    )
    mocker.patch.dict(commands.os.environ, {"RELEASE_ASSET_TRUST": "asset trust"}, clear=True)

    commands.main(
        (
            "bundle",
            "--repository",
            "team/proxy",
            "--tag",
            "v1.2.3",
            "--commit-oid",
            "a" * 40,
            "--output",
            str(tmp_path / "bundle"),
        )
    )

    acquire.assert_called_once_with(
        repository="team/proxy",
        tag="v1.2.3",
        commit_oid="a" * 40,
        trust="asset trust",
        output=tmp_path / "bundle",
    )
    assert capsys.readouterr().out == f"release bundle verified: 2 files in {tmp_path / 'bundle'}\n"
