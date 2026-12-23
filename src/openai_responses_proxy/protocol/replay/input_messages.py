"""Project portable message and agent replay items."""

from __future__ import annotations

import json

from openai_responses_proxy.protocol.replay.content import empty_assistant_placeholder
from openai_responses_proxy.protocol.replay.content import empty_developer_placeholder
from openai_responses_proxy.protocol.replay.content import project_assistant_text
from openai_responses_proxy.protocol.replay.content import project_input_content
from openai_responses_proxy.protocol.replay.content import reject as _reject

type JsonObject = dict[str, object]

_VALID_ROLES = frozenset(("user", "assistant", "developer", "system"))
_VALID_PHASES = frozenset(("commentary", "final_answer"))

_MESSAGE_FIELDS = frozenset(
    (
        "type",
        "id",
        "status",
        "role",
        "content",
        "phase",
        "name",
        "internal_chat_message_metadata_passthrough",
    )
)

_AGENT_FIELDS = frozenset(
    (
        "type",
        "id",
        "status",
        "author",
        "recipient",
        "phase",
        "content",
        "encrypted_content",
        "internal_chat_message_metadata_passthrough",
    )
)


def _unknown_fields(item: JsonObject, allowed: frozenset[str], reason: str) -> None:
    if set(item) - allowed:
        _reject(reason)


def _project_message(item: JsonObject) -> tuple[JsonObject | None, dict[str, int]]:
    _unknown_fields(item, _MESSAGE_FIELDS, "unknown_message_field")
    role = item.get("role")
    phase = item.get("phase")
    if not isinstance(role, str) or role not in _VALID_ROLES:
        _reject("invalid_message_role")
    if phase is not None and (
        role != "assistant" or not isinstance(phase, str) or phase not in _VALID_PHASES
    ):
        _reject("invalid_message_phase")
    if role == "assistant":
        if empty_assistant_placeholder(item.get("content")):
            return None, {
                "changed": 1,
                "item_ids": int("id" in item),
                "encrypted_blocks": 0,
                "omission_markers": 0,
                "local_image_items": 0,
            }
        content, changed, encrypted, markers = project_assistant_text(
            item.get("content"), encrypted_marker=False
        )
        local_images = 0
    else:
        if role == "developer" and empty_developer_placeholder(item.get("content")):
            return None, {
                "changed": 1,
                "item_ids": int("id" in item),
                "encrypted_blocks": 0,
                "omission_markers": 0,
                "local_image_items": 0,
            }
        content, changed, encrypted, markers, local_images = project_input_content(
            item.get("content"), allow_images=True, encrypted_marker=False
        )
    projected: JsonObject = {"type": "message", "role": role, "content": content}
    if phase is not None:
        projected["phase"] = phase
    return projected, {
        "changed": int(changed or projected != item),
        "item_ids": int("id" in item),
        "encrypted_blocks": encrypted,
        "omission_markers": markers,
        "local_image_items": local_images,
    }


def _agent_ciphertext(item: JsonObject) -> int:
    ciphertext = []
    if "encrypted_content" in item:
        ciphertext.append(item["encrypted_content"])
    blocks = item.get("content")
    if isinstance(blocks, list):
        for block in blocks:
            if isinstance(block, dict) and block.get("type") == "encrypted_content":
                if set(block) != {"type", "encrypted_content"}:
                    _reject("invalid_encrypted_content")
                ciphertext.append(block["encrypted_content"])
    if any(not isinstance(value, str) or not value for value in ciphertext):
        _reject("invalid_encrypted_content")
    return len(ciphertext)


def _project_agent_message(
    item: JsonObject, *, degrade_encrypted: bool = False
) -> tuple[JsonObject, dict[str, int]]:
    _unknown_fields(item, _AGENT_FIELDS, "unknown_agent_message_field")
    author, recipient = item.get("author"), item.get("recipient")
    phase = item.get("phase", "commentary")
    if not all(isinstance(value, str) and value for value in (author, recipient)):
        _reject("invalid_agent_message")
    if not isinstance(phase, str) or phase not in _VALID_PHASES:
        _reject("invalid_agent_phase")
    ciphertext = _agent_ciphertext(item)
    root_ciphertext = int("encrypted_content" in item)
    content, _changed, encrypted, markers = project_assistant_text(
        item.get("content"), encrypted_marker=True, root_ciphertext=root_ciphertext
    )
    if ciphertext and not degrade_encrypted:
        native = {
            key: value
            for key, value in item.items()
            if key not in {"internal_chat_message_metadata_passthrough", "status"}
        }
        return native, {"changed": int(native != item)}
    header = json.dumps(
        {"type": "agent_message", "author": author, "recipient": recipient},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return {
        "type": "message",
        "role": "assistant",
        "phase": phase,
        "content": header + "\n" + content,
    }, {
        "changed": 1,
        "item_ids": int("id" in item),
        "encrypted_blocks": encrypted,
        "omission_markers": markers,
        "local_image_items": 0,
    }
