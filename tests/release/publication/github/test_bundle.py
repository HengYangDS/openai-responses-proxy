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


def _acquire(output: Path, *, tag: str = "v1.2.3", trust: str = "asset trust") -> dict[str, str]:
    return observe.acquire_bundle(
        repository="team/proxy",
        tag=tag,
        commit_oid="a" * 40,
        trust=trust,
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
    """release-publication-gate D4: the parent directory is created, the output only at the end."""
    gate = mocker.patch.object(observe, "tag_run", return_value=11)
    mocker.patch.object(observe.hosted, "executable", return_value="gh")
    run = mocker.patch.object(observe.subprocess, "run", side_effect=_download)
    output = tmp_path / "artifacts" / "bundle"
    verified: list[Path] = []

    def verify(root: Path, *, trust: str, version: str) -> dict[str, str]:
        assert (trust, version) == ("asset trust", "1.2.3")
        assert not output.exists()
        verified.append(root)
        return {"SHA256SUMS": "1", "SHA256SUMS.sig": "2"}

    mocker.patch.object(observe.assembly, "verify", side_effect=verify)

    assert _acquire(output) == {"SHA256SUMS": "1", "SHA256SUMS.sig": "2"}

    gate.assert_called_once_with(repository="team/proxy", tag="v1.2.3", commit_oid="a" * 40)
    command = run.call_args.args[0]
    assert command[:7] == ("gh", "run", "download", "11", "--repo", "team/proxy", "--name")
    assert command[7] == observe.BUNDLE_ARTIFACT
    assert verified[0].parent.parent == output.parent
    assert sorted(path.name for path in output.iterdir()) == ["SHA256SUMS", "SHA256SUMS.sig"]
    assert [path.name for path in output.parent.iterdir()] == ["bundle"]


@pytest.mark.parametrize("failure", ["run", "download", "verification"])
def test_failed_acquisition_leaves_no_output_directory(
    tmp_path: Path, mocker: MockerFixture, failure: str
) -> None:
    """release-publication-gate D4: one read of the tag run, no waiting, nothing left behind."""
    gate = mocker.patch.object(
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
    assert gate.call_count == 1
    assert run.call_count == (0 if failure == "run" else 1)


@pytest.mark.parametrize(
    ("tag", "trust", "message"),
    [
        ("latest", "asset trust", "request is invalid"),
        ("v1.2.3", " ", "trust is unavailable"),
    ],
)
def test_invalid_request_is_refused_before_any_read(
    tmp_path: Path, mocker: MockerFixture, tag: str, trust: str, message: str
) -> None:
    gate = mocker.patch.object(observe, "tag_run")

    with pytest.raises(observe.GitHubProofError, match=message):
        _acquire(tmp_path / "bundle", tag=tag, trust=trust)

    gate.assert_not_called()
    assert list(tmp_path.iterdir()) == []


def test_existing_output_is_refused_unchanged(tmp_path: Path, mocker: MockerFixture) -> None:
    """release-publication-gate D4."""
    output = tmp_path / "bundle"
    output.mkdir()
    (output / "kept").write_text("kept\n", encoding="utf-8")
    gate = mocker.patch.object(observe, "tag_run")

    with pytest.raises(observe.GitHubProofError, match="already exists"):
        _acquire(output)

    gate.assert_not_called()
    assert [path.name for path in output.iterdir()] == ["kept"]


def test_output_created_during_acquisition_is_left_to_its_owner(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    """An empty directory that appears at the output path is not replaced by the bundle."""
    output = tmp_path / "bundle"
    mocker.patch.object(observe, "tag_run", return_value=11)
    mocker.patch.object(observe.hosted, "executable", return_value="gh")

    def download_while_another_writer_creates_the_output(
        command: Sequence[str], *, check: bool, capture_output: bool
    ) -> subprocess.CompletedProcess[bytes]:
        output.mkdir()
        return _download(command, check=check, capture_output=capture_output)

    mocker.patch.object(
        observe.subprocess, "run", side_effect=download_while_another_writer_creates_the_output
    )
    mocker.patch.object(observe.assembly, "verify", return_value={"SHA256SUMS": "1"})

    with pytest.raises(observe.GitHubProofError, match="already exists"):
        _acquire(output)

    assert list(output.iterdir()) == []
    assert [path.name for path in tmp_path.iterdir()] == ["bundle"]
