"""One parser and verifier for the installed payload manifest."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import PurePosixPath
from pathlib import PureWindowsPath
from typing import TYPE_CHECKING
from typing import Literal

from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import inventory

if TYPE_CHECKING:
    from pathlib import Path

ManifestFailure = Literal[
    "unavailable",
    "schema",
    "incomplete",
    "path",
    "file_set",
    "serving_file_set",
    "digest_format",
    "file_unavailable",
    "hash_mismatch",
    "serving_digest",
    "aggregate",
    "receipt_digest",
    "receipt_unavailable",
    "receipt_mismatch",
]


class ManifestError(ValueError):
    """The first rule an installed payload manifest breaks."""

    def __init__(self, kind: ManifestFailure, detail: str = "") -> None:
        """Record the broken rule and its detail."""
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.detail = detail


@dataclass(frozen=True, slots=True)
class PayloadManifest:
    """The verified manifest of one installed payload root."""

    release: str
    files: dict[str, str]
    serving_payload_sha256: str
    release_receipt_sha256: str
    manifest_sha256: str


def load(root: Path, *, require_receipt_file: bool) -> PayloadManifest:
    """Parse and verify the manifest of one installed payload root."""
    path = root / inventory.MANIFEST_FILENAME
    try:
        value: object = json.loads(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ManifestError("unavailable") from exc
    if not isinstance(value, dict):
        raise ManifestError("schema")
    if value.get("schema_version") != inventory.MANIFEST_SCHEMA_VERSION:
        raise ManifestError("schema")
    release = value.get("release")
    files = value.get("files")
    serving_files = value.get("serving_files")
    aggregate = value.get("serving_payload_sha256")
    receipt_digest = value.get("release_receipt_sha256")
    if (
        not isinstance(release, str)
        or not release
        or not isinstance(files, dict)
        or not files
        or not isinstance(serving_files, dict)
        or not serving_files
        or not isinstance(aggregate, str)
        or not isinstance(receipt_digest, str)
    ):
        raise ManifestError("incomplete")
    declared = _declared_paths(files)
    if not inventory.REQUIRED_RUNTIME_FILES.issubset(declared) or any(
        not inventory.is_runtime_file(relative) for relative in declared
    ):
        raise ManifestError("file_set")
    if sorted(serving_files) != sorted(declared):
        raise ManifestError("serving_file_set")
    for relative, expected in files.items():
        if not isinstance(expected, str) or len(expected) != digest.SHA256_HEX_LENGTH:
            raise ManifestError("digest_format", relative)
        try:
            actual = digest.sha256_file(root.joinpath(*relative.split("/")))
        except OSError as exc:
            raise ManifestError("file_unavailable", relative) from exc
        if actual != expected:
            raise ManifestError("hash_mismatch", relative)
    for relative, expected in serving_files.items():
        if files.get(relative) != expected:
            raise ManifestError("serving_digest", relative)
    try:
        actual_aggregate = inventory.validated_serving_payload_sha256(serving_files)
    except digest.PayloadDigestError as exc:
        raise ManifestError("aggregate", str(exc)) from exc
    if aggregate != actual_aggregate:
        raise ManifestError("aggregate")
    if len(receipt_digest) != digest.SHA256_HEX_LENGTH:
        raise ManifestError("receipt_digest")
    if require_receipt_file:
        try:
            actual_receipt = digest.sha256_file(root / inventory.RELEASE_RECEIPT_FILENAME)
        except OSError as exc:
            raise ManifestError("receipt_unavailable") from exc
        if actual_receipt != receipt_digest:
            raise ManifestError("receipt_mismatch")
    try:
        manifest_sha256 = digest.sha256_file(path)
    except OSError as exc:
        raise ManifestError("unavailable") from exc
    return PayloadManifest(
        release=release,
        files=files,
        serving_payload_sha256=aggregate,
        release_receipt_sha256=receipt_digest,
        manifest_sha256=manifest_sha256,
    )


def _declared_paths(files: dict[str, object]) -> set[str]:
    paths: set[str] = set()
    for relative in files:
        canonical = _canonical(relative)
        if canonical is None:
            raise ManifestError("path", _path_message(relative))
        paths.add(canonical)
    return paths


def _path_message(value: object) -> str:
    if not isinstance(value, str) or not value:
        return "installed payload path must be a non-empty string"
    return f"installed payload path is not canonical: {value!r}"


def _canonical(value: object) -> str | None:
    if not isinstance(value, str) or not value:
        return None
    relative = PurePosixPath(value)
    if (
        relative.is_absolute()
        or PureWindowsPath(value).drive
        or value.startswith("//")
        or relative.as_posix() != value
        or value.endswith("/")
        or "\\" in value
        or "\x00" in value
        or any(part in {"", ".", ".."} for part in value.split("/"))
    ):
        return None
    return value
