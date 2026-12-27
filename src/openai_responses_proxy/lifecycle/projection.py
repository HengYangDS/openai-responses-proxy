"""Installed payload manifest, integrity, and purge ownership."""

from __future__ import annotations

import contextlib
import hashlib
import json
from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import context as runtime_context
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import inventory
from openai_responses_proxy.serving import payload_manifest

if TYPE_CHECKING:
    from collections.abc import Mapping

    from openai_responses_proxy.json_value import JsonObject
    from openai_responses_proxy.json_value import ReadOnlyJsonObject


def payload_manifest_path(ctx: runtime_context.RuntimeContext) -> Path:
    """Return the installed payload manifest path."""
    return Path(ctx.payload_dir, inventory.MANIFEST_FILENAME)


def owned_payload_files(ctx: runtime_context.RuntimeContext) -> dict[str, str]:
    """Capture the exact bytes authorized by a complete current payload manifest."""
    install = Path(ctx.payload_dir)
    manifest_path = payload_manifest_path(ctx)
    if manifest_path.is_symlink():
        raise errors.InstallError("installed payload manifest is a symlink")
    if not manifest_path.exists():
        raise errors.InstallError("installed payload manifest is required")
    ok, detail = verify_payload_manifest(ctx)
    if not ok:
        raise errors.InstallError(f"installed payload integrity check failed: {detail}")
    return {
        relative: digest.sha256_file(
            owned_files.regular_file(install, relative, "installed payload purge")
        )
        for relative in sorted(owned_files.current_inventory(install))
    }


def purge_owned_files(root: Path, files: Mapping[str, str]) -> tuple[str, ...]:
    """Resume exact byte removal, preserving replacements and undeclared content."""
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        raise errors.InstallError("installed payload root is not a real directory")
    remaining_files: dict[str, tuple[tuple[int, int], ...]] = {}
    for relative, expected in files.items():
        owned_files.remove_stale_temporaries(root, relative)
        target = owned_files.path(root, owned_files.canonical_relative(relative, "payload purge"))
        if not target.exists() and not target.is_symlink():
            continue
        target = owned_files.regular_file(root, relative, "installed payload purge")
        try:
            captured = _disposal_identity(root, target)
            actual = digest.sha256_file(target)
            after = _disposal_identity(root, target)
        except OSError as exc:
            raise _disposal_failure(relative, exc) from exc
        if actual != expected or after != captured:
            raise errors.InstallError(f"installed payload purge identity changed: {relative}")
        remaining_files[relative] = captured
    for relative in sorted(
        remaining_files, key=lambda value: (-len(PurePosixPath(value).parts), value)
    ):
        target = owned_files.regular_file(root, relative, "installed payload purge")
        try:
            unchanged = (
                _disposal_identity(root, target) == remaining_files[relative]
                and hashlib.sha256(
                    owned_files.read_bytes(target, root=root, label="installed payload purge")
                ).hexdigest()
                == files[relative]
                and _disposal_identity(root, target) == remaining_files[relative]
            )
        except OSError as exc:
            raise _disposal_failure(relative, exc) from exc
        if not unchanged:
            raise errors.InstallError(f"installed payload purge identity changed: {relative}")
        try:
            target.unlink()
        except OSError as exc:
            raise _disposal_failure(relative, exc) from exc
    remove_empty_owned_directories(root, set(files))
    if residual := [
        relative
        for relative in files
        if owned_files.path(root, relative).exists()
        or owned_files.path(root, relative).is_symlink()
    ]:
        raise errors.InstallError("installed payload remains after purge: " + ", ".join(residual))
    return _remaining_paths(root)


def _disposal_failure(relative: str, error: OSError) -> errors.InstallError:
    """Preserve the safe native denial of one failed deletion."""
    return errors.InstallError(
        f"installed payload purge failed: {relative}{errors.os_error_detail(error)}"
    )


def _disposal_identity(root: Path, target: Path) -> tuple[tuple[int, int], ...]:
    """Bind a deletion to its captured file and every owned ancestor."""
    ancestors = (root / parent for parent in target.relative_to(root).parents if parent != Path())
    identities = []
    for path in (root, *ancestors, target):
        metadata = path.lstat()
        identities.append((metadata.st_dev, metadata.st_ino))
    return tuple(identities)


def manifest_serving_payload_sha256(file_digests: Mapping[str, str]) -> str:
    """Return the canonical identity of every manifest-owned serving file."""
    try:
        return inventory.validated_serving_payload_sha256(file_digests)
    except digest.PayloadDigestError as exc:
        raise errors.InstallError(str(exc)) from exc


def manifest_for_digests(
    version: str, file_digests: Mapping[str, str], receipt_sha256: str
) -> JsonObject:
    """Build the canonical current manifest from exact runtime digests."""
    serving_files = dict(file_digests)
    return {
        "schema_version": inventory.MANIFEST_SCHEMA_VERSION,
        "release": version,
        "files": dict(file_digests),
        "serving_files": serving_files,
        "serving_payload_sha256": manifest_serving_payload_sha256(serving_files),
        "release_receipt_sha256": receipt_sha256,
    }


def manifest_bytes(manifest: ReadOnlyJsonObject) -> bytes:
    """Encode a deterministic, human-readable payload manifest."""
    return (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()


def remove_empty_owned_directories(install: Path, owned: set[str]) -> None:
    """Remove empty directory residue beneath one owned file inventory."""
    directories = {
        parent
        for relative in owned
        for parent in PurePosixPath(relative).parents
        if parent != PurePosixPath(".")
    }
    for relative in sorted(directories, key=lambda value: len(value.parts), reverse=True):
        directory = owned_files.path(install, relative.as_posix())
        if directory.is_symlink() or not directory.exists():
            continue
        if not directory.is_dir():
            raise errors.InstallError(
                f"installed payload directory changed type: {relative.as_posix()}"
            )
        with contextlib.suppress(OSError):
            directory.rmdir()


def _remaining_paths(install: Path) -> tuple[str, ...]:
    if not install.exists():
        return ()
    if install.is_symlink() or not install.is_dir():
        raise errors.InstallError("installed payload root is not a real directory")
    try:
        remaining = tuple(
            sorted(path.relative_to(install).as_posix() for path in install.rglob("*"))
        )
    except OSError as exc:
        raise errors.InstallError("installed payload residue inventory failed") from exc
    if not remaining:
        try:
            install.rmdir()
        except OSError as exc:
            raise errors.InstallError("empty installed payload root removal failed") from exc
    return remaining


_MANIFEST_FAILURES: dict[payload_manifest.ManifestFailure, str] = {
    "unavailable": "installed payload manifest is unavailable",
    "schema": "manifest schema is unsupported",
    "incomplete": "manifest is incomplete",
    "path": "{detail}",
    "file_set": "manifest file set mismatch",
    "serving_file_set": "manifest serving file set mismatch",
    "digest_format": "invalid digest: {detail}",
    "file_unavailable": "installed payload file is unavailable: {detail}",
    "hash_mismatch": "hash mismatch: {detail}",
    "serving_digest": "serving digest mismatch: {detail}",
    "aggregate": "serving payload aggregate mismatch",
    "receipt_digest": "release receipt digest is invalid",
    "receipt_unavailable": "installed release receipt is unavailable",
    "receipt_mismatch": "release receipt digest mismatch",
}


def _manifest_detail(error: payload_manifest.ManifestError) -> str:
    if error.kind == "aggregate" and error.detail:
        return error.detail
    return _MANIFEST_FAILURES[error.kind].format(detail=error.detail)


def verify_payload_manifest(ctx: runtime_context.RuntimeContext) -> tuple[bool, str]:
    """Verify the installed executable and its payload manifest."""
    try:
        manifest = payload_manifest.load(Path(ctx.payload_dir), require_receipt_file=True)
    except payload_manifest.ManifestError as error:
        return False, _manifest_detail(error)
    return True, f"release {manifest.release}; {len(manifest.files)} files verified"
