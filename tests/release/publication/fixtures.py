"""Test fixture that exercises live single-peer publication evidence."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING
from typing import TypedDict

from openai_responses_proxy import product_identity
from tools.release.publication import verification as publication

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class VerifyArguments(TypedDict):
    """Exact keyword contract for the publication verifier."""

    tag: str
    git_url: str
    repository: str
    anchor: Path


VERIFY_ARGUMENTS: VerifyArguments = {
    "tag": "v1.2.3",
    "git_url": "https://github.example/team/repository.git",
    "repository": "github/repository",
    "anchor": Path("github-anchor"),
}


def forge_evidence(*, items: list[dict[str, object]] | None = None) -> dict[str, object]:
    """Return minimal matching evidence for authority tests."""
    identity: dict[str, object] = {
        "tag_object_oid": "a" * 40,
        "commit_oid": "b" * 40,
        "tree_oid": "c" * 40,
        "assets": {
            **{
                f"openai-responses-proxy-1.2.3-{platform}.tar.gz": "1" * 64
                for platform in product_identity.RELEASE_PLATFORMS
            },
            **{
                f"openai-responses-proxy-{platform}.manifest.json": "2" * 64
                for platform in product_identity.RELEASE_PLATFORMS
            },
            "SHA256SUMS": "3" * 64,
            "SHA256SUMS.sig": "4" * 64,
        },
    }
    if items is not None:
        identity["items"] = items
    return {
        "verified": True,
        "tag": "v1.2.3",
        "forges": {"github": {"provider": "github", **identity}},
    }


def verified_evidence(
    evidence: Mapping[str, object], *, mocker: MockerFixture
) -> Mapping[str, object]:
    """Run ``publication.verify`` with an offline hosted adapter."""
    forges = evidence["forges"]
    assert isinstance(forges, Mapping)
    assert all(isinstance(key, str) for key in forges)
    forge_map = {str(key): value for key, value in forges.items()}
    forge = forge_map["github"]
    assert isinstance(forge, Mapping)

    def collect_git(**_: object) -> Mapping[str, object]:
        return {str(key): value for key, value in forge.items()}

    def collect_hosted(*, repository: str, **_: object) -> Mapping[str, object]:
        commit = forge["commit_oid"]
        hosted: dict[str, object] = {
            "repository": repository,
            "ci": {
                "id": 42,
                "revision_oid": commit,
                "status": "success",
                "jobs": {"required": "success"},
            },
            "release": {
                "id": 99,
                "tag": evidence["tag"],
                "commit_oid": commit,
                "name": "OpenAI Responses Proxy v1.2.3",
                "draft": False,
                "prerelease": False,
            },
            "assets": forge["assets"],
        }
        if "items" in forge:
            hosted["items"] = forge["items"]
        return hosted

    mocker.patch.object(publication.git, "collect", side_effect=collect_git)
    mocker.patch.object(publication.github, "collect", side_effect=collect_hosted)
    mocker.patch.object(
        publication.evaluator,
        "evaluate",
        side_effect=lambda _tag, forges: {
            "verified": True,
            "forges": dict(forges),
        },
    )
    return publication.verify(**VERIFY_ARGUMENTS)
