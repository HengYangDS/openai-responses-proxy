"""Native user-command path and exact projection ownership."""

from __future__ import annotations

import contextlib
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from openai_responses_proxy import errors
from openai_responses_proxy import product_identity
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.serving import digest

if TYPE_CHECKING:
    from collections.abc import Mapping

COMMAND_NAME = product_identity.COMMAND_NAME
SNAPSHOT_FILENAME = "command.json"
SNAPSHOT_SCHEMA = 2


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Pre-transaction command-path state."""

    state: str
    path: str
    target: str
    kind: str = ""
    device: int = 0
    inode: int = 0


def path(home: str, environment: Mapping[str, str]) -> Path:
    """Return the current user's command path."""
    configured = environment.get("XDG_BIN_HOME", "")
    if configured:
        directory = Path(configured).expanduser()
        if not directory.is_absolute():
            raise errors.InstallError("XDG_BIN_HOME must be absolute")
    else:
        directory = Path(home) / ".local" / "bin"
    return directory / COMMAND_NAME


def snapshot(command_path: Path, target: Path) -> Snapshot:
    """Prove the command path is absent or owned before payload mutation."""
    state, kind = _classify(command_path, target)
    if state == "foreign":
        raise errors.InstallError("command path is occupied by another owner")
    if state == "absent":
        return Snapshot(state="absent", path=str(command_path), target=str(target))
    metadata = command_path.lstat()
    return Snapshot(
        state="owned",
        path=str(command_path),
        target=str(target),
        kind=kind,
        device=metadata.st_dev,
        inode=metadata.st_ino,
    )


def write_snapshot(root: Path, value: Snapshot) -> None:
    """Persist the command rollback fact in the transaction-owned directory."""
    owned_files.write_bytes(
        root / SNAPSHOT_FILENAME,
        snapshot_bytes(value),
        mode=0o600,
    )


def snapshot_bytes(value: Snapshot) -> bytes:
    """Encode the exact rollback carrier before it is written or disposed."""
    return digest.canonical_json(
        {
            "schema_version": SNAPSHOT_SCHEMA,
            "state": value.state,
            "path": value.path,
            "target": value.target,
            "kind": value.kind,
            "device": value.device,
            "inode": value.inode,
        }
    )


def read_snapshot(root: Path, *, expected_sha256: str | None = None) -> Snapshot:
    """Read one canonical rollback fact with its declared byte identity."""
    value = owned_files.read_canonical_json(
        root / SNAPSHOT_FILENAME, "command snapshot", expected_sha256=expected_sha256
    )
    state = value.get("state")
    path = value.get("path")
    target = value.get("target")
    kind = value.get("kind")
    device = value.get("device")
    inode = value.get("inode")
    if (
        value.get("schema_version") != SNAPSHOT_SCHEMA
        or not isinstance(state, str)
        or state not in {"absent", "owned"}
        or not isinstance(path, str)
        or not path
        or not Path(path).is_absolute()
        or not isinstance(target, str)
        or not target
        or not Path(target).is_absolute()
        or not isinstance(kind, str)
        or kind not in {"", "symlink"}
        or type(device) is not int
        or type(inode) is not int
        or (state == "absent" and any((kind, device, inode)))
        or (state == "owned" and not all((kind, device, inode)))
    ):
        raise errors.InstallError("command snapshot is invalid")
    return Snapshot(
        state=state,
        path=path,
        target=target,
        kind=kind,
        device=device,
        inode=inode,
    )


def project(command_path: Path, target: Path, previous: Snapshot | None = None) -> None:
    """Atomically expose the complete installed runtime through one command."""
    if target.is_symlink() or not target.is_file():
        raise errors.InstallError("installed command target is not a regular file")
    state, _kind = _classify(command_path, target)
    if state == "foreign" and not _matches_snapshot(command_path, previous):
        raise errors.InstallError("command path is occupied by another owner")
    previous_path = Path(previous.path) if previous is not None else command_path
    owned_previous = (
        previous
        if previous is not None and previous_path != command_path and previous.state == "owned"
        else None
    )
    if state == "owned":
        if owned_previous is not None:
            _remove_snapshot(previous_path, owned_previous)
        return
    temporary = command_path.with_name(f".{command_path.name}.tmp-{os.getpid()}-{uuid.uuid4().hex}")
    removed_previous = False
    try:
        command_path.parent.mkdir(parents=True, exist_ok=True)
        temporary.symlink_to(target)
        if owned_previous is not None:
            _remove_snapshot(previous_path, owned_previous)
            removed_previous = True
        temporary.replace(command_path)
    except (OSError, errors.InstallError) as exc:
        detail = errors.failure_summary(exc)
        if removed_previous and owned_previous is not None:
            try:
                _restore_snapshot(previous_path, Path(owned_previous.target), owned_previous)
            except errors.InstallError as restore_error:
                raise errors.InstallError(
                    f"native command projection failed: {detail}; "
                    "restoring the previous command link also failed: "
                    f"{errors.failure_summary(restore_error)}"
                ) from restore_error
        raise errors.InstallError(f"native command projection failed: {detail}") from exc
    finally:
        _discard_temporary(temporary)
    if _classify(command_path, target)[0] != "owned":
        raise errors.InstallError("native command projection ownership is unproved")


def require_detachable(command_path: Path, target: Path, previous: Snapshot) -> str:
    """Admit candidate removal without changing the command projection."""
    state, _kind = _classify(command_path, target)
    if state == "foreign" and not _matches_snapshot(command_path, previous):
        raise errors.InstallError("command path changed ownership")
    return state


def detach(command_path: Path, target: Path, previous: Snapshot) -> None:
    """Remove only the current candidate link or the proved prior link."""
    if require_detachable(command_path, target, previous) == "absent":
        return
    try:
        command_path.unlink()
    except OSError as exc:
        raise errors.InstallError("native command removal failed") from exc


def require_restorable(command_path: Path, target: Path, previous: Snapshot) -> None:
    """Admit prior-link restoration without changing the command projection."""
    previous_path = Path(previous.path)
    if previous.state == "owned" and _matches_snapshot(previous_path, previous):
        return
    if _classify(command_path, target)[0] == "foreign":
        raise errors.InstallError("command path changed ownership")


def restore(command_path: Path, target: Path, previous: Snapshot) -> None:
    """Restore the exact prior link state after payload restoration."""
    require_restorable(command_path, target, previous)
    previous_path = Path(previous.path)
    if previous.state == "owned" and _matches_snapshot(previous_path, previous):
        return
    state, _kind = _classify(command_path, target)
    if state == "foreign":
        raise errors.InstallError("command path changed ownership")
    if state == "owned":
        try:
            command_path.unlink()
        except OSError as exc:
            raise errors.InstallError("native command restoration failed") from exc
    if previous.state == "owned":
        _restore_snapshot(previous_path, Path(previous.target), previous)


def remove(command_path: Path, target: Path) -> bool:
    """Remove only a live command link still owned by this payload."""
    state, _kind = _classify(command_path, target)
    if state == "absent":
        return False
    if state == "foreign":
        raise errors.InstallError("command path changed ownership")
    try:
        command_path.unlink()
    except OSError as exc:
        raise errors.InstallError("native command removal failed") from exc
    return True


def status(command_path: Path, target: Path) -> dict[str, object]:
    """Return one read-only command discoverability result."""
    state, kind = _classify(command_path, target)
    return {
        "state": state,
        "kind": kind or None,
        "path": str(command_path),
    }


def status_without_payload(command_path: Path) -> dict[str, object]:
    """Return the command's state where no payload generation is selected to own it.

    Whatever is at the path then is another owner's.
    """
    return {
        "state": "foreign" if os.path.lexists(command_path) else "absent",
        "kind": None,
        "path": str(command_path),
    }


def require_absent(command_path: Path) -> None:
    """Refuse a command path that holds anything, where no payload generation can own it."""
    if os.path.lexists(command_path):
        raise errors.InstallError("command path changed ownership")


def _classify(command_path: Path, target: Path) -> tuple[str, str]:
    if not os.path.lexists(command_path):
        return "absent", ""
    try:
        if command_path.is_symlink() and command_path.resolve(strict=False) == target.resolve(
            strict=False
        ):
            return "owned", "symlink"
    except OSError:
        pass
    return "foreign", ""


def _remove_snapshot(command_path: Path, previous: Snapshot) -> None:
    if not _matches_snapshot(command_path, previous):
        raise errors.InstallError("command path changed ownership")
    try:
        command_path.unlink()
    except OSError as exc:
        raise errors.InstallError("native command removal failed") from exc


def _restore_snapshot(command_path: Path, target: Path, previous: Snapshot) -> None:
    temporary = command_path.with_name(f".{command_path.name}.tmp-{os.getpid()}-{uuid.uuid4().hex}")
    try:
        if previous.kind != "symlink":
            raise errors.InstallError("command snapshot kind is invalid")
        command_path.parent.mkdir(parents=True, exist_ok=True)
        temporary.symlink_to(target)
        temporary.replace(command_path)
    except OSError as exc:
        raise errors.InstallError("native command restoration failed") from exc
    finally:
        _discard_temporary(temporary)


def _discard_temporary(temporary: Path) -> None:
    """Remove one temporary link without replacing the failure that left it."""
    with contextlib.suppress(OSError):
        temporary.unlink(missing_ok=True)


def _matches_snapshot(command_path: Path, previous: Snapshot | None) -> bool:
    if (
        previous is None
        or previous.state != "owned"
        or Path(previous.path) != command_path
        or not os.path.lexists(command_path)
    ):
        return False
    try:
        metadata = command_path.lstat()
    except OSError:
        return False
    return (
        metadata.st_dev == previous.device
        and metadata.st_ino == previous.inode
        and _classify(command_path, Path(previous.target)) == ("owned", previous.kind)
    )
