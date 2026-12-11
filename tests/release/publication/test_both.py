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


def test_both_refuses_a_reused_workspace_before_either_peer_publishes(
    tmp_path: Path, mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A workspace the GitHub publisher cannot use stops the run before GitLab writes (F2)."""
    _environment(monkeypatch)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "downloaded-assets").write_bytes(b"asset")
    github = mocker.patch.object(publication_cli, "_github")
    gitlab = mocker.patch.object(publication_cli, "_gitlab")

    with pytest.raises(publication_cli.PublicationError, match="workspace must be new or empty"):
        publication_cli._both(
            github_repository="team/repository",
            gitlab_api_base="https://gitlab.example/api/v4",
            gitlab_project_id=101,
            tag="v1.2.3",
            commit_oid="a" * 40,
            assets=tmp_path,
            workspace=workspace,
            gitlab_credential_kind=publication_cli.gitlab.CredentialKind.GLAB,
            checkout=tmp_path,
        )

    github.assert_not_called()
    gitlab.assert_not_called()


def test_both_refuses_a_gitlab_base_it_cannot_serve_before_github_publishes(
    tmp_path: Path, mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A wrong GitLab address stops the run before the GitHub Release is created (F1)."""
    _environment(monkeypatch)
    github = mocker.patch.object(publication_cli, "_github")
    gitlab = mocker.patch.object(publication_cli, "_gitlab")

    with pytest.raises(publication_cli.PublicationError, match="/api/v4"):
        publication_cli._both(
            github_repository="team/repository",
            gitlab_api_base="https://gitlab.example/v2",
            gitlab_project_id=101,
            tag="v1.2.3",
            commit_oid="a" * 40,
            assets=tmp_path,
            workspace=tmp_path / "workspace",
            gitlab_credential_kind=publication_cli.gitlab.CredentialKind.GLAB,
            checkout=tmp_path,
        )

    github.assert_not_called()
    gitlab.assert_not_called()
