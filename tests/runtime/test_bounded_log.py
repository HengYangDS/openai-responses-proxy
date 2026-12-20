"""Contracts for the single bounded, secret-safe local log primitive."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.runtime import bounded_log
from tests.lifecycle.fixtures import assert_private_log_mode

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture


class BoundedLogTests:
    def test_append_redacts_bounds_rotates_and_mirrors(self, tmp_path: Path) -> None:
        path = tmp_path / "runtime.log"
        path.write_bytes(b"x" * 32)
        mirrored: list[str] = []

        bounded_log.append(
            path,
            "authorization: Bearer private-token encrypted=gAAAA-secret tail " + "x" * 2048,
            max_bytes=16,
            backup_count=1,
            mirror=mirrored.append,
        )

        text = path.read_text(encoding="utf-8")
        assert "private-token" not in text
        assert "gAAAA-secret" not in text
        assert "log_retention_discarded_oversized_bytes=32" in text
        assert "[truncated]" in text
        assert mirrored == [text]
        assert_private_log_mode(path.stat().st_mode & 0o777)

    def test_rotate_rejects_non_files_and_removes_oversized_backups(self, tmp_path: Path) -> None:
        path = tmp_path / "runtime.log"
        path.mkdir()
        with pytest.raises(OSError, match="not a regular file"):
            bounded_log.rotate(path, 1, max_bytes=4, backup_count=1)

        path.rmdir()
        path.write_text("current", encoding="utf-8")
        backup = path.with_name("runtime.log.1")
        backup.write_text("oversized", encoding="utf-8")

        discarded = bounded_log.rotate(path, 1, max_bytes=4, backup_count=1)

        assert discarded == len("current") + len("oversized")
        assert not backup.exists()

    def test_append_is_best_effort_for_file_and_mirror_failures(
        self, tmp_path: Path, *, mocker: MockerFixture
    ) -> None:
        path = tmp_path / "runtime.log"
        path.mkdir()
        mirror = mocker.Mock(side_effect=OSError("closed"))

        bounded_log.append(path, "event=ignored", max_bytes=16, backup_count=0, mirror=mirror)

        mirror.assert_called_once()

    @pytest.mark.parametrize(
        ("message", "secret"),
        [
            ("Authorization: Basic dXNlcjpwYXNz", "dXNlcjpwYXNz"),
            ('{"api_key": "secret value"}', "secret value"),
            ("api_key='quoted-secret'", "quoted-secret"),
            ('"authorization": "Bearer abc.def"', "abc.def"),
            ("bearer opaque-token", "opaque-token"),
            ('{"api_key": "it\'s secret"}', "it's secret"),
            ("api_key='say \"hi\" secret'", 'say "hi" secret'),
        ],
    )
    def test_redaction_covers_scheme_and_quoted_shapes(self, message: str, secret: str) -> None:
        redacted = bounded_log.redact(message)

        assert secret not in redacted
        assert "[redacted]" in redacted

    def test_append_does_not_follow_a_symbolic_link(self, tmp_path: Path) -> None:
        target = tmp_path / "target.log"
        target.write_text("original", encoding="utf-8")
        path = tmp_path / "runtime.log"
        path.symlink_to(target)

        bounded_log.append(path, "event=ignored", max_bytes=1024, backup_count=0)

        assert target.read_text(encoding="utf-8") == "original"
        assert path.is_symlink()

    def test_append_opens_the_log_without_following_and_with_a_private_mode(
        self, tmp_path: Path, *, mocker: MockerFixture
    ) -> None:
        path = tmp_path / "runtime.log"
        open_ = mocker.patch.object(bounded_log.os, "open", wraps=bounded_log.os.open)

        bounded_log.append(path, "event=line", max_bytes=1024, backup_count=0)

        [call] = open_.call_args_list
        assert call.args[0] == path
        nofollow = getattr(bounded_log.os, "O_NOFOLLOW", 0)
        assert call.args[1] & nofollow == nofollow
        assert call.args[2] == 0o600
