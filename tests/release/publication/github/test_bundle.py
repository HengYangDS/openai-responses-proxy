"""Acquisition of the signed release bundle from the tag's GitHub Verify run."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tools.release.artifact import format as release_assets
from tools.release.publication.github import observe

if TYPE_CHECKING:
    from collections.abc import Sequence

    from pytest_mock import MockerFixture


def _acquire(output: Path) -> dict[str, str]:
    return observe.acquire_bundle(
        repository="team/proxy",
        tag="v1.2.3",
        commit_oid="a" * 40,
        trust="asset trust",
        output=output,
    )


def _download(
    command: Sequence[str], *, check: bool, capture_output: bool
) -> subprocess.CompletedProcess[bytes]:
    """Write the artifact where `gh run download --dir` was told to."""
    assert (check, capture_output) == (True, True)
    target = Path(command[command.index("--dir") + 1])
    target.mkdir(parents=True)
    for name in ("SHA256SUMS", "SHA256SUMS.sig"):
        (target / name).write_bytes(name.encode())
    return subprocess.CompletedProcess(command, 0, b"", b"")


def test_bundle_of_the_passed_tag_run_is_exposed_only_after_verification(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    """release-publication-gate D4."""
    gate = mocker.patch.object(observe, "tag_run", return_value=11)
    mocker.patch.object(observe.hosted, "executable", return_value="gh")
    run = mocker.patch.object(observe.subprocess, "run", side_effect=_download)
    verified: list[Path] = []

    def verify(root: Path, *, trust: str) -> dict[str, str]:
        assert trust == "asset trust"
        assert not (tmp_path / "bundle").exists()
        verified.append(root)
        return {"SHA256SUMS": "1", "SHA256SUMS.sig": "2"}

    mocker.patch.object(observe.assembly, "verify", side_effect=verify)

    assert _acquire(tmp_path / "bundle") == {"SHA256SUMS": "1", "SHA256SUMS.sig": "2"}

    gate.assert_called_once_with(repository="team/proxy", tag="v1.2.3", commit_oid="a" * 40)
    command = run.call_args.args[0]
    assert command[:7] == ("gh", "run", "download", "11", "--repo", "team/proxy", "--name")
    assert command[7] == observe.BUNDLE_ARTIFACT
    assert verified[0].parent.parent == tmp_path
    assert sorted(path.name for path in (tmp_path / "bundle").iterdir()) == [
        "SHA256SUMS",
        "SHA256SUMS.sig",
    ]
    assert [path.name for path in tmp_path.iterdir()] == ["bundle"]


@pytest.mark.parametrize("failure", ["run", "download", "verification"])
def test_failed_acquisition_leaves_no_output_directory(
    tmp_path: Path, mocker: MockerFixture, failure: str
) -> None:
    """release-publication-gate D4."""
    mocker.patch.object(
        observe,
        "tag_run",
        side_effect=observe.GitHubProofError("GitHub Verify run is missing")
        if failure == "run"
        else None,
        return_value=11,
    )
    mocker.patch.object(observe.hosted, "executable", return_value="gh")
    run = mocker.patch.object(
        observe.subprocess,
        "run",
        side_effect=subprocess.CalledProcessError(1, "gh") if failure == "download" else _download,
    )
    mocker.patch.object(
        observe.assembly,
        "verify",
        side_effect=release_assets.AssetError("release asset signature is invalid"),
    )

    with pytest.raises(observe.GitHubProofError):
        _acquire(tmp_path / "bundle")

    assert list(tmp_path.iterdir()) == []
    assert run.call_count == (0 if failure == "run" else 1)


def test_existing_output_is_refused_unchanged(tmp_path: Path, mocker: MockerFixture) -> None:
    """release-publication-gate D4."""
    output = tmp_path / "bundle"
    output.mkdir()
    (output / "kept").write_text("kept\n", encoding="utf-8")
    gate = mocker.patch.object(observe, "tag_run")

    with pytest.raises(observe.GitHubProofError, match="request is invalid"):
        _acquire(output)

    gate.assert_not_called()
    assert [path.name for path in output.iterdir()] == ["kept"]
