"""The atomic owned-file write: every failure is bounded, named and leaves no residue."""

from __future__ import annotations

import errno
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING
from typing import BinaryIO
from typing import Self

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import owned_files

if TYPE_CHECKING:
    from types import TracebackType

    from pytest_mock import MockerFixture

PHASES = ("open", "write", "fsync", "replace")


class _FailingWriter:
    """A temporary file stream whose write fails as the device would."""

    def __init__(self, stream: BinaryIO, failure: OSError) -> None:
        self._stream = stream
        self._failure = failure

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._stream.close()

    def write(self, content: bytes) -> int:
        del content
        raise self._failure


def _inject(phase: str, failure: OSError, *, mocker: MockerFixture) -> None:
    """Fail the primitive's own call for one phase of the temporary file's life."""
    match phase:
        case "open":
            real_open = os.open

            def open_failing(path: str | Path, flags: int, mode: int = 0o777) -> int:
                if ".tmp-" in os.fspath(path):
                    raise failure
                return real_open(path, flags, mode)

            mocker.patch.object(owned_files.os, "open", side_effect=open_failing)
        case "write":
            real_fdopen = os.fdopen
            mocker.patch.object(
                owned_files.os,
                "fdopen",
                side_effect=lambda descriptor, mode: _FailingWriter(
                    real_fdopen(descriptor, mode), failure
                ),
            )
        case "fsync":
            mocker.patch.object(owned_files.os, "fsync", side_effect=failure)
        case _:
            mocker.patch.object(Path, "replace", side_effect=failure)


@pytest.mark.parametrize("phase", PHASES)
@pytest.mark.parametrize("code", [errno.ENOSPC, errno.EIO])
@pytest.mark.parametrize("prior", [None, b"prior bytes"])
def test_a_failed_atomic_write_keeps_the_target_and_names_the_failure(
    tmp_path: Path, *, phase: str, code: int, prior: bytes | None, mocker: MockerFixture
) -> None:
    directory = tmp_path / "state"
    directory.mkdir()
    target = directory / "record.json"
    if prior is not None:
        target.write_bytes(prior)
    _inject(phase, OSError(code, os.strerror(code), "/private/path"), mocker=mocker)

    with pytest.raises(errors.InstallError) as raised:
        owned_files.write_bytes(target, b"next bytes", mode=0o600, root=tmp_path)

    assert str(raised.value) == (
        f"owned file could not be written: state/record.json (OS error {code})"
    )
    assert "/private/path" not in str(raised.value)
    mocker.stopall()
    if prior is None:
        assert not target.exists()
    else:
        assert target.read_bytes() == prior
    assert sorted(path.name for path in directory.iterdir()) == (
        [] if prior is None else ["record.json"]
    )


def test_a_successful_atomic_write_leaves_only_its_target(tmp_path: Path) -> None:
    target = tmp_path / "record.json"
    owned_files.write_bytes(target, b"next bytes", mode=0o600, root=tmp_path)

    assert target.read_bytes() == b"next bytes"
    assert [path.name for path in tmp_path.iterdir()] == ["record.json"]
    assert re.fullmatch(r"0o600", oct(target.stat().st_mode & 0o777))
