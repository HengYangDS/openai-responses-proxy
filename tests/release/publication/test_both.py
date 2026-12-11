"""The composition root refuses one peer's inputs before either peer writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release.publication import __main__ as publication_cli

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST", "trust")
    monkeypatch.setenv("RELEASE_ASSET_TRUST", "trust")
    monkeypatch.setenv("CI_JOB_TOKEN", "token")


def _both(tmp_path: Path, *, gitlab_api_base: str, workspace: Path) -> None:
    """Run the dual command with job-token inputs and one caller-chosen address and workspace."""
    publication_cli._both(
        github_repository="team/repository",
        gitlab_api_base=gitlab_api_base,
        gitlab_project_id=101,
        tag="v1.2.3",
        commit_oid="a" * 40,
        assets=tmp_path,
        workspace=workspace,
        gitlab_credential_kind=publication_cli.gitlab.CredentialKind.JOB_TOKEN,
        checkout=tmp_path,
    )


def test_both_refuses_a_reused_workspace_before_either_peer_publishes(
    tmp_path: Path, mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A workspace the GitHub publisher cannot use stops the run before GitLab writes (F2)."""
    _environment(monkeypatch)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "downloaded-assets").write_bytes(b"asset")
    github = mocker.patch.object(publication_cli, "_github")
    gitlab = mocker.patch.object(publication_cli, "_gitlab_publish")

    with pytest.raises(publication_cli.PublicationError, match="workspace must be new or empty"):
        _both(tmp_path, gitlab_api_base="https://gitlab.example/api/v4", workspace=workspace)

    github.assert_not_called()
    gitlab.assert_not_called()


@pytest.mark.parametrize(
    ("gitlab_api_base", "reason"),
    [
        ("https://gitlab.example/v2", "/api/v4"),
        ("https://gitlab.example:notaport/api/v4", "invalid port"),
        ("https://:8080/api/v4", "names no host"),
    ],
)
def test_both_refuses_a_gitlab_base_it_cannot_serve_before_github_publishes(
    tmp_path: Path,
    mocker: MockerFixture,
    monkeypatch: pytest.MonkeyPatch,
    gitlab_api_base: str,
    reason: str,
) -> None:
    """A wrong GitLab address stops the run before the GitHub Release is created (F1)."""
    _environment(monkeypatch)
    github = mocker.patch.object(publication_cli, "_github")
    gitlab = mocker.patch.object(publication_cli, "_gitlab_publish")

    with pytest.raises(publication_cli.PublicationError, match=reason):
        _both(tmp_path, gitlab_api_base=gitlab_api_base, workspace=tmp_path / "workspace")

    github.assert_not_called()
    gitlab.assert_not_called()


def test_both_names_each_missing_gitlab_input_before_github_publishes(
    tmp_path: Path, mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A missing GitLab credential and trust are each named by the variable that supplies them."""
    _environment(monkeypatch)
    monkeypatch.delenv("CI_JOB_TOKEN")
    monkeypatch.delenv("RELEASE_ASSET_TRUST")
    github = mocker.patch.object(publication_cli, "_github")

    with pytest.raises(publication_cli.PublicationError) as failure:
        _both(tmp_path, gitlab_api_base="https://gitlab.example", workspace=tmp_path / "workspace")

    assert "CI_JOB_TOKEN" in str(failure.value)
    assert "RELEASE_ASSET_TRUST" in str(failure.value)
    github.assert_not_called()
