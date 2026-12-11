"""GitLab publication inputs are completed or refused before any request is sent."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release.publication.gitlab import observe as gitlab_observe
from tools.release.publication.gitlab import publish

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("https://gitlab.example", "https://gitlab.example/api/v4"),
        ("https://gitlab.example/", "https://gitlab.example/api/v4"),
        ("https://gitlab.example/api/v4", "https://gitlab.example/api/v4"),
        ("https://gitlab.example/api/v4/", "https://gitlab.example/api/v4"),
        ("https://gitlab.example/gitlab/api/v4", "https://gitlab.example/gitlab/api/v4"),
        ("http://192.168.64.101:18086", "http://192.168.64.101:18086/api/v4"),
    ],
)
def test_api_root_accepts_an_origin_and_completes_the_api_root(given: str, expected: str) -> None:
    assert gitlab_observe.api_root(given) == expected


@pytest.mark.parametrize(
    ("given", "reason"),
    [
        ("gitlab.example", "must be an HTTP"),
        ("ftp://gitlab.example", "must be an HTTP"),
        ("https://user:secret@gitlab.example", "must not carry credentials"),
        ("https://gitlab.example?scope=api", "must not carry a query"),
        ("https://gitlab.example#api", "must not carry a query or fragment"),
        ("https://gitlab.example/v2", "/api/v4"),
        ("https://:8080/api/v4", "names no host"),
        ("https://gitlab.example:notaport", "invalid port"),
        ("https://gitlab.example:99999/api/v4", "invalid port"),
    ],
)
def test_api_root_refuses_an_address_it_cannot_serve(given: str, reason: str) -> None:
    with pytest.raises(ValueError, match=reason) as failure:
        gitlab_observe.api_root(given)
    assert "secret" not in str(failure.value)


def test_publication_completes_an_origin_base_before_any_request(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    """A base copied from the instance address is completed before the tag is read (F1)."""
    source = tmp_path / "assets"
    source.mkdir()
    (source / "asset").write_bytes(b"asset")
    mocker.patch.object(publish, "_verify", return_value=["asset"])
    pipeline = mocker.patch.object(
        publish,
        "_verify_tag_pipeline",
        side_effect=publish.GitLabPublishError("stopped after the address check"),
    )

    with pytest.raises(publish.GitLabPublishError, match="stopped after the address check"):
        publish.publish(
            api_base="https://gitlab.example",
            project_id=101,
            tag="v1.2.3",
            commit_oid="a" * 40,
            token="redacted",
            credential_kind=publish.CredentialKind.PRIVATE_TOKEN,
            source=source,
            trust="trust",
        )

    assert pipeline.call_args.kwargs["api_base"] == "https://gitlab.example/api/v4"


def _preflight(
    tmp_path: Path,
    *,
    project_id: int = 101,
    tag: str = "v1.2.3",
    commit_oid: str = "a" * 40,
    source: Path | None = None,
) -> str:
    """Call the publication preflight with one otherwise usable input set."""
    return publish.preflight(
        api_base="https://gitlab.example",
        project_id=project_id,
        tag=tag,
        commit_oid=commit_oid,
        source=tmp_path if source is None else source,
    )


def test_preflight_returns_the_completed_api_root_for_usable_inputs(tmp_path: Path) -> None:
    assert _preflight(tmp_path) == "https://gitlab.example/api/v4"


def test_preflight_names_each_unusable_input(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    linked = tmp_path / "linked"
    linked.symlink_to(real, target_is_directory=True)
    cases = (
        (lambda: _preflight(tmp_path, tag="latest"), "not a release tag"),
        (lambda: _preflight(tmp_path, commit_oid="a" * 39), "full object id"),
        (lambda: _preflight(tmp_path, project_id=0), "project id must be positive"),
        (lambda: _preflight(tmp_path, source=tmp_path / "absent"), "asset directory is invalid"),
        (lambda: _preflight(tmp_path, source=linked), "asset directory is invalid"),
    )
    for call, reason in cases:
        with pytest.raises(publish.GitLabPublishError, match=reason):
            call()
