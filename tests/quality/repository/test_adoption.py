"""Repository adoption and independent publication declarations."""

from __future__ import annotations

import tomllib

from tests.quality.fixtures import ROOT
from tests.quality.fixtures import git


def test_openspec_material_scope_covers_every_repository_carrier() -> None:
    profile = tomllib.loads((ROOT / ".ethos/profile.toml").read_text(encoding="utf-8"))

    assert profile["openspec"]["material_paths"] == ["**"]


def test_publication_topology_has_only_declared_independent_peers() -> None:
    publication = tomllib.loads((ROOT / ".ethos/release.toml").read_text(encoding="utf-8"))[
        "publication"
    ]

    # ETHOS 0.2.0-beta.6 retired the local command fields: publish admits the proof Attestation.
    assert set(publication) == {"peers"}
    assert publication["peers"] == [
        {
            "id": "github",
            "provider": "github",
            "role": "public_distribution",
            "git_remote": "github",
            "capabilities": ["repository", "ci_cd", "publication"],
            "ci_surface": ".github/workflows/verify.yml",
        },
    ]


def test_release_binding_delegates_role_and_signature_policy_to_ethos() -> None:
    workspace = tomllib.loads((ROOT / ".ethos/workspace.toml").read_text(encoding="utf-8"))
    release = tomllib.loads((ROOT / ".ethos/release.toml").read_text(encoding="utf-8"))

    assert set(workspace) == {"commit_policy"}
    assert release["release"] == {"mirror": "accepted_ff"}


def test_commit_policy_restricts_scopes_without_redeclaring_grammar() -> None:
    workspace = tomllib.loads((ROOT / ".ethos/workspace.toml").read_text(encoding="utf-8"))
    assert set(workspace["commit_policy"]) == {"scopes"}
    scopes = workspace["commit_policy"]["scopes"]
    assert scopes
    assert len(scopes) == len(set(scopes))


def test_tracked_root_entries_name_the_repository_carriers() -> None:
    tracked = git(ROOT, "ls-files").stdout.decode().splitlines()
    assert sorted({line.split("/", 1)[0] for line in tracked}) == [
        ".config",
        ".editorconfig",
        ".ethos",
        ".gitattributes",
        ".github",
        ".gitignore",
        "AGENTS.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "LICENSE",
        "README.md",
        "VERSION",
        "docs",
        "noxfile.py",
        "openspec",
        "package-lock.json",
        "package.json",
        "pyproject.toml",
        "src",
        "tests",
        "tools",
        "uv.lock",
    ]
