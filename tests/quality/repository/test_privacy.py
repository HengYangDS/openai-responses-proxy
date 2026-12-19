"""Source-level privacy and client-ownership boundary contracts."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tests.quality.fixtures import ROOT

if TYPE_CHECKING:
    import pytest


REFUSED_CLIENT_INTERFACE_PHRASES = (
    "fully quit & reopen",
    "start a new codex thread",
    "conversation",
    "config.toml",
)


def test_lifecycle_never_reads_or_prescribes_client_state() -> None:
    text = "\n".join(
        Path(ROOT, relative).read_text(encoding="utf-8").lower()
        for relative in (
            "src/openai_responses_proxy/lifecycle/install.py",
            "src/openai_responses_proxy/lifecycle/uninstall.py",
        )
    )
    assert [phrase for phrase in REFUSED_CLIENT_INTERFACE_PHRASES if phrase in text] == []


def test_control_and_data_planes_keep_explicit_privacy_boundaries(
    subtests: pytest.Subtests,
) -> None:
    cases = (
        (
            ("src/openai_responses_proxy/lifecycle/control.py",),
            ("def status",),
            ("AIGW", "ChatGPT", "JetBrains"),
        ),
        (
            ("src/openai_responses_proxy/serving/entrypoint.py",),
            (),
            (
                "OPENAI_RESPONSES_PROXY_DUMP_BODIES",
                "OPENAI_RESPONSES_PROXY_DUMP_HEADERS",
                "reject-",
            ),
        ),
        (
            ("src/openai_responses_proxy/runtime/config.py",),
            (
                'product_identity.environment_name("PROXY_LOG_MAX_BYTES")',
                'product_identity.environment_name("PROXY_LOG_BACKUP_COUNT")',
                'product_identity.environment_name("WATCHDOG_LOG_MAX_BYTES")',
                'product_identity.environment_name("WATCHDOG_LOG_BACKUP_COUNT")',
            ),
            ("OPENAI_RESPONSES_PROXY_PROXY_LOG_MAX_BYTES",),
        ),
    )
    for paths, required, forbidden in cases:
        source = "\n".join((ROOT / path).read_text(encoding="utf-8") for path in paths)
        with subtests.test(paths=paths):
            for value in required:
                assert value in source
            for value in forbidden:
                assert value not in source
