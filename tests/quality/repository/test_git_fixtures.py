"""Quality fixture Git isolation contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.quality.fixtures import git

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

IDENTITY = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid")


def test_quality_git_ignores_inherited_git_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    named = tmp_path / "named"
    named.mkdir()
    git(named, "init", "-q", "--initial-branch=named")
    (named / "file.txt").write_text("named\n", encoding="utf-8")
    git(named, "add", "--", "file.txt")
    git(named, *IDENTITY, "commit", "-q", "-m", "named")
    named_head = git(named, "rev-parse", "HEAD").stdout
    named_index = git(named, "ls-files", "--stage").stdout

    fixture = tmp_path / "fixture"
    fixture.mkdir()
    git(fixture, "init", "-q", "--initial-branch=fixture")
    monkeypatch.setenv("GIT_DIR", str(named / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(named))
    monkeypatch.setenv("GIT_INDEX_FILE", str(named / ".git" / "index"))
    (fixture / "other.txt").write_text("other\n", encoding="utf-8")
    git(fixture, "add", "--", "other.txt")
    git(fixture, *IDENTITY, "commit", "-q", "-m", "fixture")

    assert git(fixture, "rev-parse", "HEAD").stdout != named_head
    assert git(fixture, "ls-files").stdout == b"other.txt\n"
    assert git(named, "rev-parse", "HEAD").stdout == named_head
    assert git(named, "ls-files", "--stage").stdout == named_index
