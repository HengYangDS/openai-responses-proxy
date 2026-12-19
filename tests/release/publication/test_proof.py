"""Pure contracts for publication proof evaluation over the declared peers."""

from __future__ import annotations

import operator
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

import pytest

from openai_responses_proxy import product_identity
from openai_responses_proxy.lifecycle import artifact
from tests.release.artifact.fixtures import RETIRED_PLATFORM
from tests.release.artifact.fixtures import version_before
from tests.release.publication.fixtures import VERIFY_ARGUMENTS
from tests.release.publication.fixtures import VerifyArguments
from tests.release.publication.fixtures import forge_evidence
from tests.release.publication.fixtures import verified_evidence
from tools.release.artifact import format as product_assets
from tools.release.publication import evaluator
from tools.release.publication import verification as publication

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def _forge(
    provider: str,
    *,
    repository: str,
    tag_object_oid: str,
    commit_oid: str,
    tree: str = "c" * 40,
    version: str = "1.2.3",
    platforms: tuple[str, ...] = product_assets.RELEASE_PLATFORMS,
) -> dict[str, object]:
    return {
        "provider": provider,
        "repository": repository,
        "tag": f"v{version}",
        "tag_object_oid": tag_object_oid,
        "commit_oid": commit_oid,
        "tree_oid": tree,
        "anchor_sha256": "f" * 64,
        "signature_verified": True,
        "assets": {
            **{product_assets.archive_name(version, platform): "1" * 64 for platform in platforms},
            **{product_assets.manifest_name(platform): "2" * 64 for platform in platforms},
            "SHA256SUMS": "3" * 64,
            "SHA256SUMS.sig": "4" * 64,
        },
        "ci": {
            "id": 42,
            "revision_oid": commit_oid,
            "status": "success",
        },
        "release": {
            "id": 99,
            "tag": f"v{version}",
            "commit_oid": commit_oid,
            "name": f"OpenAI Responses Proxy v{version}",
            "draft": False,
            "prerelease": False,
        },
    }


def _github_forge(*, tree: str = "c" * 40) -> dict[str, object]:
    return _forge(
        "github",
        repository="example/github",
        tag_object_oid="a" * 40,
        commit_oid="d" * 40,
        tree=tree,
    )


def _release_forge(
    provider: str, version: str, platforms: tuple[str, ...] = product_assets.RELEASE_PLATFORMS
) -> dict[str, object]:
    """Return matching evidence of one release version that carries the given platforms."""
    return _forge(
        provider,
        repository=f"example/{provider}",
        tag_object_oid="a" * 40,
        commit_oid="d" * 40,
        version=version,
        platforms=platforms,
    )


class PublicationProofContracts:
    """Admit only complete publications of one source tree on the declared peers."""

    @pytest.mark.parametrize("retired", [True, False], ids=["retired-assets", "supported-only"])
    def test_a_predecessor_verifies_its_supported_platforms(self, *, retired: bool) -> None:
        """A release before RELEASE_PLATFORMS_SINCE may also carry a retired platform (D4)."""
        version = version_before(product_identity.RELEASE_PLATFORMS_SINCE)
        carried = (*product_assets.RELEASE_PLATFORMS, *((RETIRED_PLATFORM,) if retired else ()))

        result = evaluator.evaluate(
            f"v{version}", {"github": _release_forge("github", version, carried)}
        )

        assert result["verified"], result["reasons"]
        forges = cast("dict[str, dict[str, object]]", result["forges"])
        assert set(cast("dict[str, str]", forges["github"]["assets"])) == (
            product_assets.release_asset_names(version, product_assets.RELEASE_PLATFORMS)
        )

    def test_a_release_from_the_platform_set_on_refuses_another_platform(self) -> None:
        version = product_identity.RELEASE_PLATFORMS_SINCE
        carried = (*product_assets.RELEASE_PLATFORMS, RETIRED_PLATFORM)
        exact = _release_forge("github", version)

        assert evaluator.evaluate(f"v{version}", {"github": exact})["verified"]
        result = evaluator.evaluate(
            f"v{version}", {"github": _release_forge("github", version, carried)}
        )
        assert not result["verified"]
        assert result["reasons"] == ["github.invalid_evidence"]

    def test_one_declared_peer_is_a_complete_proof(self) -> None:
        result = evaluator.evaluate("v1.2.3", {"github": _github_forge()})

        assert result["verified"], result["reasons"]
        assert result["schema_version"] == 2
        assert result["reasons"] == []

    def test_no_declared_peer_is_refused(self) -> None:
        result = evaluator.evaluate("v1.2.3", {})

        assert not result["verified"]
        assert result["reasons"] == ["publication_peers_absent"]

    @pytest.mark.parametrize(
        "changed", ["tag_object_oid", "commit_oid", "tree_oid", "anchor_sha256", "assets"]
    )
    def test_differing_peers_are_refused(self, changed: str) -> None:
        other = _github_forge()
        other["provider"] = "mirror"
        if changed == "commit_oid":
            other["commit_oid"] = "e" * 40
            cast("dict[str, object]", other["ci"])["revision_oid"] = "e" * 40
            cast("dict[str, object]", other["release"])["commit_oid"] = "e" * 40
        elif changed == "assets":
            assets = cast("dict[str, str]", other["assets"])
            assets[next(iter(assets))] = "e" * 64
        elif changed == "anchor_sha256":
            other["anchor_sha256"] = "e" * 64
        else:
            other[changed] = "e" * 40

        result = evaluator.evaluate("v1.2.3", {"github": _github_forge(), "mirror": other})

        assert not result["verified"]
        assert "peer_payloads_differ" in cast("list[str]", result["reasons"])

    def test_valid_proof_remains_evidence_only(self) -> None:
        result = evaluator.evaluate("v1.2.3", {"github": _github_forge()})

        assert result["verified"]
        assert set(result) == {"schema_version", "tag", "verified", "reasons", "forges"}
        forges = cast("dict[str, dict[str, object]]", result["forges"])
        assert forges["github"]["provider"] == "github"
        assert "jobs" not in cast("dict[str, object]", forges["github"]["ci"])

    def test_unknown_fields_fail_closed(self) -> None:
        github = _github_forge()
        github["unexpected"] = "value"

        result = evaluator.evaluate("v1.2.3", {"github": github})

        assert not result["verified"]
        assert result["reasons"] == ["github.invalid_evidence"]

    def test_rejects_unverified_signature(self) -> None:
        github = _github_forge()
        github["signature_verified"] = False
        result = evaluator.evaluate("v1.2.3", {"github": github})
        assert not result["verified"]
        assert "github.signature_unverified" in cast("list[str]", result["reasons"])

    def test_rejects_incomplete_forge_asset_inventory(self) -> None:
        github = _github_forge()
        assets = cast("dict[str, str]", github["assets"])
        for platform in product_assets.RELEASE_PLATFORMS[1:]:
            assets.pop(f"openai-responses-proxy-1.2.3-{platform}.tar.gz")
            assets.pop(f"openai-responses-proxy-{platform}.manifest.json")

        result = evaluator.evaluate("v1.2.3", {"github": github})

        assert not result["verified"]
        assert "github.invalid_evidence" in cast("list[str]", result["reasons"])

    def test_rejects_wrong_ci_revision_and_release_identity(self) -> None:
        github = _github_forge()
        ci = github["ci"]
        assert isinstance(ci, dict)
        cast("dict[str, object]", ci)["revision_oid"] = "0" * 40
        release = github["release"]
        assert isinstance(release, dict)
        cast("dict[str, object]", release)["draft"] = True
        result = evaluator.evaluate("v1.2.3", {"github": github})
        assert not result["verified"]
        reasons = cast("list[str]", result["reasons"])
        assert "github.ci_revision_mismatch" in reasons
        assert "github.release_draft" in reasons

    def test_invalid_shapes_and_all_semantic_mismatches_fail_closed(
        self, subtests: pytest.Subtests
    ) -> None:
        invalid = {
            "tag": "latest",
            "repository": "",
            "tag_object_oid": "not-an-oid",
            "anchor_sha256": "not-a-digest",
            "assets": {},
            "ci": [],
        }
        for field, value in invalid.items():
            evidence = _github_forge()
            evidence[field] = value
            with subtests.test(field=field):
                assert evaluator._evaluate_forge("github", "v1.2.3", evidence)[0] is None

        evidence = _github_forge()
        cast("dict[str, object]", evidence["assets"])["SHA256SUMS"] = "not-a-digest"
        assert evaluator._evaluate_forge("github", "v1.2.3", evidence)[0] is None

        evidence = _github_forge()
        cast("dict[str, object]", evidence["release"]).pop("name")
        assert evaluator._evaluate_forge("github", "v1.2.3", evidence)[0] is None

        evidence = _github_forge()
        ci = cast("dict[str, object]", evidence["ci"])
        release = cast("dict[str, object]", evidence["release"])
        ci.update(status="failed")
        release.update(
            tag="v0.0.0",
            commit_oid="0" * 40,
            name="wrong",
            draft=True,
            prerelease=True,
        )
        result = evaluator.evaluate("v1.2.3", {"github": evidence})
        reasons = cast("list[str]", result["reasons"])
        for expected in (
            "github.ci_not_successful",
            "github.release_tag_mismatch",
            "github.release_commit_mismatch",
            "github.release_name_mismatch",
            "github.release_prerelease",
        ):
            assert expected in reasons


class PublicationEvidenceContracts:
    """Verify immutable, secret-free publication evidence without installation authority."""

    def test_publication_owner_imports_semantic_collaborators(self) -> None:
        assert publication.evaluator is evaluator

    def test_evidence_projection_has_no_installation_capability(
        self, *, mocker: MockerFixture
    ) -> None:
        assert sorted(name for name in vars(artifact) if not name.startswith("_")) == [
            "ArtifactError",
            "ArtifactFile",
            "FrozenJsonObject",
            "JsonObject",
            "Literal",
            "Mapping",
            "Path",
            "RECEIPT_SCHEMA",
            "ReadOnlyJsonObject",
            "VerifiedArtifact",
            "admit",
            "annotations",
            "claim",
            "dataclass",
            "digest",
            "errors",
            "freeze_object",
            "hashlib",
            "inventory",
            "io",
            "is_json_object",
            "json",
            "mint",
            "override",
            "product_identity",
            "re",
            "subprocess",
            "system_tools",
            "tarfile",
            "tempfile",
            "thaw_value",
            "weakref",
            "zlib",
        ]
        assert sorted(name for name in vars(publication) if not name.startswith("_")) == [
            "Callable",
            "Mapping",
            "PublicationError",
            "Sequence",
            "TYPE_CHECKING",
            "annotations",
            "evaluator",
            "freeze_object",
            "git",
            "github",
            "identity",
            "verify",
        ]
        assert verified_evidence(forge_evidence(), mocker=mocker)["verified"]

    def test_publication_verifier_fails_closed_on_invalid_inputs(
        self, *, mocker: MockerFixture
    ) -> None:
        arguments = VERIFY_ARGUMENTS
        mocker.patch.object(
            publication.git,
            "collect",
            side_effect=publication.git.GitProofError("offline"),
        )
        with pytest.raises(publication.PublicationError, match="unavailable or invalid") as failure:
            publication.verify(**arguments)
        assert failure.value.reasons == ("github.remote_git_evidence_invalid",)

        invalid_tag: VerifyArguments = {**arguments, "tag": "latest"}
        with pytest.raises(publication.PublicationError, match="exact vMAJOR") as failure:
            publication.verify(**invalid_tag)
        assert failure.value.reasons == ("release_tag_invalid",)

    def test_publication_verifier_composes_validated_adapter_evidence(
        self, *, mocker: MockerFixture
    ) -> None:
        commit = "b" * 40
        git_evidence = {
            "tag_object_oid": "a" * 40,
            "commit_oid": commit,
            "tree_oid": "c" * 40,
            "anchor_sha256": "f" * 64,
            "signature_verified": True,
        }
        assets = dict.fromkeys(
            product_assets.release_asset_names("1.2.3", product_assets.RELEASE_PLATFORMS),
            "1" * 64,
        )

        def collect_git(*, provider: str, **_: object) -> dict[str, object]:
            return {"provider": provider, "tag": "v1.2.3", **git_evidence}

        def collect_hosted(*, repository: str, **_: object) -> dict[str, object]:
            return {
                "repository": repository,
                "ci": {
                    "id": 42,
                    "revision_oid": commit,
                    "status": "success",
                    "jobs": {"required": "success"},
                },
                "release": {
                    "id": 99,
                    "tag": "v1.2.3",
                    "commit_oid": commit,
                    "name": "OpenAI Responses Proxy v1.2.3",
                    "draft": False,
                    "prerelease": False,
                },
                "assets": assets,
            }

        mocker.patch.object(publication.git, "collect", side_effect=collect_git)
        mocker.patch.object(publication.github, "collect", side_effect=collect_hosted)

        result = publication.verify(**VERIFY_ARGUMENTS)

        assert result["verified"] is True
        forges = result["forges"]
        assert isinstance(forges, Mapping)
        assert set(forges) == {"github"}
        for forge in forges.values():
            assert isinstance(forge, Mapping)
            ci = forge["ci"]
            assert isinstance(ci, Mapping)
            assert set(ci) == {"id", "revision_oid", "status"}

    def test_publication_verifier_rejects_unverified_and_malformed_results(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        identity = {
            "tag_object_oid": "a" * 40,
            "commit_oid": "b" * 40,
            "tree_oid": "c" * 40,
        }
        arguments = VERIFY_ARGUMENTS
        hosted = {
            "repository": "example/repository",
            "ci": {"id": 1, "revision_oid": "b" * 40, "status": "success"},
            "release": {},
            "assets": {},
        }
        for result, message in (
            ({"verified": False}, "did not verify"),
            ({"verified": True, "forges": []}, "malformed"),
        ):
            mocker.patch.object(publication.git, "collect", return_value=identity)
            mocker.patch.object(publication.github, "collect", return_value=hosted)
            mocker.patch.object(
                publication.evaluator,
                "evaluate",
                side_effect=lambda *_args, result=result: result,
            )
            with (
                subtests.test(result=result),
                pytest.raises(publication.PublicationError, match=message),
            ):
                publication.verify(**arguments)

    def test_publication_evidence_is_deeply_frozen(self, *, mocker: MockerFixture) -> None:
        evidence = verified_evidence(forge_evidence(items=[{"value": 1}]), mocker=mocker)
        forges = evidence["forges"]
        assert isinstance(forges, Mapping)
        github = forges["github"]
        assert isinstance(github, Mapping)
        items = github["items"]
        assert isinstance(items, tuple)
        item = items[0]
        assert isinstance(item, Mapping)
        with pytest.raises(TypeError):
            operator.setitem(item, "value", 2)
