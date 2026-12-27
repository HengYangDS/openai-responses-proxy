"""Freeze the exact loaded serving payload before listener startup."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import TypeGuard

from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import inventory
from openai_responses_proxy.serving import payload_manifest

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

_RUNTIME_PAYLOAD_FIELDS = {
    "release": "release",
    "serving_payload_sha256": "serving_payload_sha256",
    "release_receipt_sha256": "release_receipt_sha256",
    "payload_manifest_sha256": "manifest_sha256",
}
PAYLOAD_SELECTOR_FILENAME = "payload-selection.json"
PAYLOAD_SELECTOR_SCHEMA = 1
PAYLOAD_GENERATIONS_DIRNAME = "generations"
_PAYLOAD_SELECTOR_FIELDS = frozenset({"schema_version", "active", "predecessor"})
_PAYLOAD_GENERATION_NAME = re.compile(r"^[0-9a-f]{32}$")


@dataclass(frozen=True, slots=True)
class LoadedPayloadIdentity:
    """Release and source identities captured before listener startup."""

    release: str
    serving_payload_sha256: str
    release_receipt_sha256: str
    manifest_sha256: str
    root: Path

    def handoff(self) -> dict[str, str]:
        """Return the fields exchanged by protocol-v2 handoff."""
        return {
            "release": self.release,
            "serving_payload_sha256": self.serving_payload_sha256,
            "release_receipt_sha256": self.release_receipt_sha256,
            "manifest_sha256": self.manifest_sha256,
        }


@dataclass(frozen=True, slots=True)
class PayloadSelection:
    """The sole active payload generation and optional retained predecessor."""

    active: str
    predecessor: str | None


def runtime_payload_matches(runtime: Mapping[str, object], expected: Mapping[str, object]) -> bool:
    """Match one runtime snapshot to the canonical payload identity fields."""
    return all(
        runtime.get(runtime_field) == expected.get(expected_field)
        for runtime_field, expected_field in _RUNTIME_PAYLOAD_FIELDS.items()
    )


def freeze_loaded_payload(executable: Path) -> LoadedPayloadIdentity | None:
    """Validate and freeze the manifest-owned files loaded by this process."""
    try:
        root = _runtime_root(executable)
        return _identity(root, _loaded_manifest(root, require_receipt_file=False))
    except (
        IndexError,
        OSError,
        TypeError,
        ValueError,
        json.JSONDecodeError,
        digest.PayloadDigestError,
    ):
        return None


def selected_payload_executable(executable: Path) -> Path:
    """Resolve the selector-bound generation executable from one loaded payload."""
    loaded = freeze_loaded_payload(executable)
    if loaded is None:
        raise ValueError("loaded payload identity is unavailable")
    store = loaded.root.parent
    if store.name != PAYLOAD_GENERATIONS_DIRNAME or not is_payload_generation_name(
        loaded.root.name
    ):
        raise ValueError("loaded payload is outside the payload generation store")
    control_root = store.parent
    selected = read_payload_selection(control_root / PAYLOAD_SELECTOR_FILENAME)
    candidate = control_root / PAYLOAD_GENERATIONS_DIRNAME / selected.active / inventory.EXECUTABLE
    if not candidate.is_file() or candidate.is_symlink():
        raise ValueError("selected payload executable is unavailable")
    resolved = candidate.resolve(strict=True)
    selected_identity = committed_payload(resolved)
    if selected_identity is None or selected_identity.root != candidate.parents[1]:
        raise ValueError("selected payload identity is invalid")
    return resolved


def read_payload_selection(selector: Path) -> PayloadSelection:
    """Read the one canonical selector schema shared by runtime and lifecycle code."""
    if selector.is_symlink() or not selector.is_file():
        raise ValueError("payload generation selector is invalid")
    try:
        content = selector.read_bytes()
        value: object = json.loads(content.decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("payload generation selector is invalid") from exc
    if (
        not isinstance(value, dict)
        or set(value) != _PAYLOAD_SELECTOR_FIELDS
        or type(value.get("schema_version")) is not int
        or value.get("schema_version") != PAYLOAD_SELECTOR_SCHEMA
        or digest.canonical_json(value) != content
    ):
        raise ValueError("payload generation selector is invalid")
    active = require_payload_generation_name(value.get("active"))
    predecessor_value = value.get("predecessor")
    predecessor = (
        None if predecessor_value is None else require_payload_generation_name(predecessor_value)
    )
    if predecessor == active:
        raise ValueError("payload generation selector is invalid")
    return PayloadSelection(active, predecessor)


def is_payload_generation_name(value: object) -> TypeGuard[str]:
    """Return whether a value is one canonical immutable-generation identifier."""
    return isinstance(value, str) and _PAYLOAD_GENERATION_NAME.fullmatch(value) is not None


def require_payload_generation_name(value: object) -> str:
    """Return one canonical immutable-generation identifier."""
    if not is_payload_generation_name(value):
        raise ValueError("payload generation identity is invalid")
    return value


def committed_payload(executable: Path) -> LoadedPayloadIdentity | None:
    """Return the complete successor identity currently committed on disk."""
    try:
        root = _runtime_root(executable)
        return _identity(root, _loaded_manifest(root, require_receipt_file=True))
    except (
        IndexError,
        KeyError,
        OSError,
        TypeError,
        ValueError,
        digest.PayloadDigestError,
    ):
        return None


def is_earlier_payload_shape(executable: Path) -> bool:
    """Return whether a generation's manifest declares a payload shape older than this release's."""
    try:
        schema = _read_manifest(_runtime_root(executable) / inventory.MANIFEST_FILENAME).get(
            "schema_version"
        )
    except IndexError, OSError, TypeError, ValueError:
        return False
    return type(schema) is int and 0 < schema < inventory.MANIFEST_SCHEMA_VERSION


def _runtime_root(executable: Path) -> Path:
    resolved = executable.resolve(strict=True)
    root = resolved.parents[1]
    if resolved != root / inventory.EXECUTABLE:
        raise ValueError("executable is outside the installed runtime identity")
    return root


_MANIFEST_MESSAGES: dict[payload_manifest.ManifestFailure, str] = {
    "unavailable": "installed payload manifest is unavailable",
    "schema": "installed manifest schema mismatch",
    "incomplete": "installed manifest is incomplete",
    "path": "installed inventory does not match the executable platform",
    "file_set": "installed inventory does not match the executable platform",
    "serving_file_set": "serving digest mismatch",
    "digest_format": "installed payload digest mismatch",
    "file_unavailable": "installed payload file is unavailable",
    "hash_mismatch": "installed payload digest mismatch",
    "serving_digest": "serving digest mismatch",
    "aggregate": "installed successor identity mismatch",
    "receipt_digest": "installed successor identity mismatch",
    "receipt_unavailable": "installed release receipt is unavailable",
    "receipt_mismatch": "installed successor identity mismatch",
}


def _loaded_manifest(root: Path, *, require_receipt_file: bool) -> payload_manifest.PayloadManifest:
    try:
        return payload_manifest.load(root, require_receipt_file=require_receipt_file)
    except payload_manifest.ManifestError as exc:
        message = _MANIFEST_MESSAGES[exc.kind]
        if exc.kind == "file_unavailable" and exc.detail:
            message = f"{message}: {exc.detail}"
        raise ValueError(message) from exc


def _identity(root: Path, manifest: payload_manifest.PayloadManifest) -> LoadedPayloadIdentity:
    return LoadedPayloadIdentity(
        manifest.release,
        manifest.serving_payload_sha256,
        manifest.release_receipt_sha256,
        manifest.manifest_sha256,
        root,
    )


def _read_manifest(path: Path) -> dict[str, object]:
    value: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise TypeError("payload manifest must be an object")
    return {key: item for key, item in value.items() if isinstance(key, str)}
