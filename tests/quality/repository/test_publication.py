"""Release governance contract observations, distinct from product metadata."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal

import pytest

from tests.quality.fixtures import ROOT
from tools.release import metadata

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


@pytest.mark.parametrize(
    ("carrier", "before", "after", "diagnostic"),
    [
        ("README.md", "# OpenAI Responses Proxy", "# Other", "formal Project Name"),
        (
            ".gitlab-ci.yml",
            "python -m tools.release.metadata",
            "unrelated",
            "release and governance checker",
        ),
        (".gitlab-ci.yml", "verify-release-tag:", "other-tag:", "exact trusted product tag"),
        (".gitlab-ci.yml", "", "\npublish-gitlab-release:\n", "must not rebuild"),
        (
            "docs/operations/forge-operations.md",
            "tools.forge.audit",
            "other",
            "read-only parity audit",
        ),
        (
            "docs/operations/forge-operations.md",
            "fast-forward or idempotent",
            "other",
            "exact object publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "ethos publish --ref refs/heads/dev",
            "ethos publish --ref refs/heads/other",
            "ETHOS branch publication",
        ),
        (
            ".ethos/release.toml",
            'branches = ["main", "dev"]',
            'branches = ["main", "dev", "next"]',
            "ETHOS branch publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "ethos publish --retire",
            "ethos publish",
            "ETHOS branch publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "`Admission`",
            "`Other`",
            "ETHOS branch publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "python -m tools.release.metadata --prepare-release",
            "python -m tools.release.metadata",
            "ETHOS tag publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "ethos land --release",
            "ethos land",
            "ETHOS tag publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "ethos land --release",
            "ethos land --release --tag v<VERSION>",
            "derives it from VERSION",
        ),
        (
            "docs/operations/forge-operations.md",
            "--apply --authorize --root",
            "--tag v<VERSION> --apply --authorize --root",
            "derives it from VERSION",
        ),
        (
            ".ethos/release.toml",
            'tags = ["v*"]',
            'tags = ["release-*"]',
            "ETHOS tag publication",
        ),
        (
            "docs/operations/forge-operations.md",
            "",
            "\ncommit-author-name\n",
            "couple shared history",
        ),
    ],
)
def test_governance_reader_detects_contradicted_public_contract(
    carrier: Literal[
        "README.md", ".gitlab-ci.yml", "docs/operations/forge-operations.md", ".ethos/release.toml"
    ],
    before: Literal[
        "# OpenAI Responses Proxy",
        "python -m tools.release.metadata",
        "verify-release-tag:",
        "",
        "tools.forge.audit",
        "fast-forward or idempotent",
        "ethos publish --ref refs/heads/dev",
        'branches = ["main", "dev"]',
        "ethos publish --retire",
        "`Admission`",
        "python -m tools.release.metadata --prepare-release",
        "ethos land --release",
        "--apply --authorize --root",
        'tags = ["v*"]',
    ],
    after: Literal[
        "# Other",
        "unrelated",
        "other-tag:",
        "\npublish-gitlab-release:\n",
        "other",
        "ethos publish --ref refs/heads/other",
        'branches = ["main", "dev", "next"]',
        "ethos publish",
        "`Other`",
        "python -m tools.release.metadata",
        "ethos land",
        "ethos land --release --tag v<VERSION>",
        "--tag v<VERSION> --apply --authorize --root",
        'tags = ["release-*"]',
        "\ncommit-author-name\n",
    ],
    diagnostic: Literal[
        "formal Project Name",
        "release and governance checker",
        "exact trusted product tag",
        "must not rebuild",
        "read-only parity audit",
        "exact object publication",
        "ETHOS branch publication",
        "ETHOS tag publication",
        "derives it from VERSION",
        "couple shared history",
    ],
    mocker: MockerFixture,
) -> None:
    original = Path.read_text

    def read(path: Path, encoding: str | None = None, errors: str | None = None) -> str:
        content = original(path, encoding, errors)
        if path == ROOT / carrier:
            return content.replace(before, after) if before else content + after
        return content

    mocker.patch.object(Path, "read_text", read)
    with pytest.raises(ValueError, match=diagnostic):
        metadata.check_governance_contract()


def test_governance_requires_real_repository_carriers(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    mocker.patch.object(metadata, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="missing governance documents"):
        metadata.check_governance_contract()


@pytest.mark.parametrize(
    ("operations", "expected"),
    [
        ("ethos land --release --tag v1\n", True),
        ("ethos land --release --expect-head h \\\n  --tag v1\n", True),
        ("ethos land --release --expect-head h \\\n  --tag-anchor signer\n", False),
        ("ethos land --release --expect-head h \\\n  --apply --authorize\n", False),
    ],
)
def test_release_command_tag_is_matched_as_a_whole_option(
    operations: str, *, expected: bool
) -> None:
    assert metadata._release_command_passes_tag(operations) is expected


def test_forge_publication_has_no_implicit_actor_or_trust_source() -> None:
    source = (ROOT / "tools" / "release" / "tag_signature.py").read_text(encoding="utf-8")
    assert "packaging/release" not in source
    assert "/Users/" not in source
    assert "$HOME/.ssh" not in source
    assert "anchor" in source


def test_publication_has_importable_command_and_peer_owners() -> None:
    for owner in ("__main__", "verification", "github.publish", "gitlab.publish"):
        assert importlib.util.find_spec(f"tools.release.publication.{owner}") is not None
