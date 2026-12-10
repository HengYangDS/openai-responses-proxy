"""The reads a supply reading rests on, exercised against stubbed publishers and registries."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Self

from tools.quality import supply_sources as sources

if TYPE_CHECKING:
    import pytest

DIGEST = "a" * 64


def _completed(stdout: str = "", *, returncode: int = 0, stderr: str = "") -> object:
    """A finished process carrying the output a test wants read."""
    return subprocess.CompletedProcess(args=(), returncode=returncode, stdout=stdout, stderr=stderr)


def _returning(value: object) -> object:
    """A stub that answers every call with one value."""

    def answer(*_args: object, **_kwargs: object) -> object:
        return value

    return answer


def _answering(answers: list[object]) -> object:
    """A stub that answers each call with the next value it was given."""
    remaining = iter(answers)

    def answer(*_args: object, **_kwargs: object) -> object:
        return next(remaining)

    return answer


def _refusing(message: str) -> object:
    """A stub that fails every call with one reason."""

    def answer(*_args: object, **_kwargs: object) -> object:
        raise OSError(message)

    return answer


class _Response:
    """A URL response whose headers carry one registry digest."""

    def __init__(self, digest: str) -> None:
        self.headers = {"Docker-Content-Digest": digest}

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_exc: object) -> None:
        return None


def test_pypi_takes_the_earliest_upload_of_each_unyanked_release(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    answer = {
        "releases": {
            "1.0": [
                {"upload_time_iso_8601": "2026-12-02T00:00:00Z"},
                {"upload_time_iso_8601": "2026-12-01T00:00:00Z"},
            ],
            "1.1": [{"upload_time_iso_8601": "2026-12-03T00:00:00Z", "yanked": True}],
            "1.2": [],
        }
    }
    monkeypatch.setattr(sources, "_fetch", _returning(answer))
    assert sources._pypi("alpha") == {"1.0": dt.datetime(2026, 12, 1, tzinfo=dt.UTC)}


def test_pypi_answers_nothing_for_another_shape(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning([]))
    assert sources._pypi("alpha") == {}


def test_npm_reads_only_versions_the_package_publishes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    answer = {
        "time": {"1.0.0": "2026-12-01T00:00:00Z", "modified": "2026-12-02T00:00:00Z"},
        "versions": {"1.0.0": {}},
    }
    monkeypatch.setattr(sources, "_fetch", _returning(answer))
    assert sources._npm("@scope/name") == {"1.0.0": dt.datetime(2026, 12, 1, tzinfo=dt.UTC)}


def test_npm_answers_nothing_for_another_shape(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning(None))
    assert sources._npm("alpha") == {}


def test_github_keeps_only_published_stable_releases(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    releases = [
        {"draft": True, "prerelease": False, "published_at": "2026-12-01", "tag_name": "v9.9.9"},
        {"draft": False, "prerelease": True, "published_at": "2026-12-01", "tag_name": "v8.8.8"},
        {"draft": False, "prerelease": False, "published_at": None, "tag_name": "v7.7.7"},
        {"draft": False, "prerelease": False, "published_at": "2026-12-01", "tag_name": "notes"},
        {
            "draft": False,
            "prerelease": False,
            "published_at": "2026-12-02T00:00:00Z",
            "tag_name": "v1.2.3",
        },
        {
            "draft": False,
            "prerelease": False,
            "published_at": "2026-12-03T00:00:00Z",
            "tag_name": "lychee-v2.0.0",
        },
    ]
    monkeypatch.setattr(sources.subprocess, "run", _returning(_completed(json.dumps(releases))))
    assert sources._github("owner/repo") == {
        "1.2.3": dt.datetime(2026, 12, 2, tzinfo=dt.UTC),
        "2.0.0": dt.datetime(2026, 12, 3, tzinfo=dt.UTC),
    }


def test_github_answers_nothing_for_an_empty_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sources.subprocess, "run", _returning(_completed()))
    assert sources._github("owner/repo") == {}


def test_the_node_index_keeps_the_requested_line(monkeypatch: pytest.MonkeyPatch) -> None:
    index = [
        {"version": "v26.15.0", "date": "2026-12-01"},
        {"version": "v25.9.0", "date": "2026-12-02"},
    ]
    monkeypatch.setattr(sources, "_fetch", _returning(index))
    assert sources._node_index("26") == {"26.15.0": dt.datetime(2026, 12, 1, tzinfo=dt.UTC)}


def test_the_node_index_answers_nothing_for_another_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning({}))
    assert sources._node_index("26") == {}


def test_the_python_index_keeps_the_requested_series(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    index = [
        {"name": "Python 3.14.11", "release_date": "2026-12-09"},
        {"name": "Python 3.13.9", "release_date": "2026-12-01"},
    ]
    monkeypatch.setattr(sources, "_fetch", _returning(index))
    assert sources._python_index("3.14") == {"3.14.11": dt.datetime.fromisoformat("2026-12-09")}


def test_the_python_index_answers_nothing_for_another_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning(None))
    assert sources._python_index("3.14") == {}


def test_a_hub_digest_is_read_through_its_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning({"token": "t"}))
    monkeypatch.setattr(
        sources.urllib.request, "urlopen", _returning(_Response(f"sha256:{DIGEST}"))
    )
    assert sources._registry_digest("hub", "library/python", "3.14.11-bookworm") == DIGEST


def test_a_ghcr_digest_is_read_through_its_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning({"token": "t"}))
    monkeypatch.setattr(
        sources.urllib.request, "urlopen", _returning(_Response(f"sha256:{DIGEST}"))
    )
    assert sources._registry_digest("ghcr", "jdx/mise", "2026.12.5-debian") == DIGEST


def test_a_digest_read_without_a_token_is_absent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning("not a mapping"))
    assert sources._registry_digest("ghcr", "jdx/mise", "2026.12.5-debian") is None


def test_a_digest_read_without_a_sha256_answer_is_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sources, "_fetch", _returning({"token": "t"}))
    monkeypatch.setattr(sources.urllib.request, "urlopen", _returning(_Response("")))
    assert sources._registry_digest("ghcr", "jdx/mise", "2026.12.5-debian") is None


def _pin_root(tmp_path: Path) -> tuple[Path, str]:
    """A root whose toolchains model pins one release image by digest."""
    graph = tmp_path / ".config/ci/graph"
    graph.mkdir(parents=True)
    (graph / "toolchains.cue").write_text(
        f'linuxImage: "python:3.14.11-bookworm@sha256:{DIGEST}"\n', encoding="utf-8"
    )
    return tmp_path, ".config/ci/graph/toolchains.cue"


def test_digest_rows_report_a_same_tag_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, model = _pin_root(tmp_path)
    monkeypatch.setattr(sources, "_registry_digest", _returning("b" * 64))
    rows = sources.digest_rows(root, (model, model))
    assert len(rows) == 1
    assert rows[0]["move"] is True
    assert rows[0]["digest_pinned"] == DIGEST


def test_digest_rows_keep_an_unreadable_registry_as_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, model = _pin_root(tmp_path)
    monkeypatch.setattr(sources, "_registry_digest", _refusing("registry unavailable"))
    rows = sources.digest_rows(root, (model,))
    assert rows[0]["move"] is False
    assert rows[0]["error"] == "registry unavailable"


def test_lock_rows_answer_nothing_without_a_lock(tmp_path: Path) -> None:
    assert sources.lock_rows(tmp_path) == []


def test_uv_lock_reports_the_updates_it_would_make(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    monkeypatch.setattr(
        sources.subprocess, "run", _returning(_completed("Update alpha v1.0 -> v1.1\n"))
    )
    rows = sources.lock_rows(tmp_path)
    assert rows[0]["pin"] == "uv.lock"
    assert rows[0]["lock_moves"] == ["Update alpha v1.0 -> v1.1"]
    assert rows[0]["move"] is True


def test_uv_lock_keeps_a_failed_refresh_as_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    monkeypatch.setattr(
        sources.subprocess, "run", _returning(_completed("boom", returncode=2, stderr="bad"))
    )
    rows = sources.lock_rows(tmp_path)
    assert rows[0]["move"] is False
    assert "bad" in str(rows[0]["error"])


def _package_root(tmp_path: Path) -> Path:
    """A root holding the two npm files a lock refresh reads."""
    (tmp_path / "package.json").write_text("{}", encoding="utf-8")
    (tmp_path / "package-lock.json").write_text(
        json.dumps({"packages": {"node_modules/alpha": {"version": "1.0.0"}}}), encoding="utf-8"
    )
    return tmp_path


def _moving_npm(version: str) -> object:
    """A stub that refreshes the copied lock to one other version."""

    def run(*args: object, **_kwargs: object) -> object:
        command = args[0]
        assert isinstance(command, list)
        prefix = command[command.index("--prefix") + 1]
        (Path(prefix) / "package-lock.json").write_text(
            json.dumps({"packages": {"node_modules/alpha": {"version": version}}}),
            encoding="utf-8",
        )
        return _completed()

    return run


def test_npm_lock_names_each_package_that_would_move(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _package_root(tmp_path)
    monkeypatch.setattr(sources.subprocess, "run", _moving_npm("1.1.0"))
    row = sources._npm_lock_row(root)
    assert row["lock_moves"] == ["alpha 1.0.0 -> 1.1.0"]
    assert row["move"] is True


def test_npm_lock_keeps_a_failed_refresh_as_a_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _package_root(tmp_path)
    monkeypatch.setattr(
        sources.subprocess, "run", _returning(_completed("bad", returncode=1, stderr="no"))
    )
    row = sources._npm_lock_row(root)
    assert row["move"] is False
    assert "bad" in str(row["error"])


def test_the_guest_mise_is_read_from_its_host(monkeypatch: pytest.MonkeyPatch) -> None:
    listing = _completed(f"UUID NAME\nabc123 {sources.GUEST}\n")
    version = _completed("2026.12.5 macos-arm64\n")
    monkeypatch.setattr(sources.subprocess, "run", _answering([listing, version]))
    assert sources.guest_mise() == ("2026.12.5", "")


def test_a_missing_guest_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sources.subprocess, "run", _returning(_completed("UUID NAME\n")))
    assert sources.guest_mise() == ("", f"guest {sources.GUEST!r} not found")


def test_an_unreadable_guest_mise_keeps_its_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    listing = _completed(f"abc {sources.GUEST}\n")
    monkeypatch.setattr(
        sources.subprocess, "run", _answering([listing, _completed("", stderr="no mise\n")])
    )
    assert sources.guest_mise() == ("", "no mise")


def test_a_guest_probe_that_cannot_run_keeps_its_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sources.subprocess, "run", _refusing("prlctl absent"))
    assert sources.guest_mise() == ("", "prlctl absent")


def test_releases_names_one_reader_per_declared_kind(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    published = {"1": dt.datetime(2026, 12, 1, tzinfo=dt.UTC)}
    monkeypatch.setattr(sources, "_pypi", _returning(dict(published)))
    monkeypatch.setattr(sources, "_npm", _returning(dict(published)))
    monkeypatch.setattr(sources, "_github", _returning({}))
    monkeypatch.setattr(sources, "_node_index", _returning({}))
    monkeypatch.setattr(sources, "_python_index", _returning({}))
    assert sources.releases("alpha", "1.0.0", "pyproject.toml [project]") == published
    assert sources.releases("alpha", "1.0.0", "package.json") == published
    assert sources.releases("node", "26.15.0", "mise node") == {}
    assert sources.releases("npm", "12.2.3", "mise npm") == published
    assert sources.releases("python", "3.14.11", "mise python") == {}
    assert sources.releases("uv", "0.13.13", "mise uv") == published
    assert sources.releases("tamasfe/taplo", "0.9.0", "mise aqua:tamasfe/taplo") == {}
    assert sources.releases("renovatebot/renovate", "45.24.5", "mise vars.renovate_image") == {}
    assert sources.releases("unknown", "1.0.0", "elsewhere") is None
