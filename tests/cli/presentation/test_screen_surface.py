"""The repository's one screen writer and the absence of direct screen writes."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from openai_responses_proxy.cli import application
from openai_responses_proxy.cli import outcome
from openai_responses_proxy.cli import presentation
from tests.cli.fixtures import invoke

if TYPE_CHECKING:
    import pytest
    from pytest_mock import MockerFixture

_ROOT = Path(__file__).resolve().parents[3]
_SCREEN_FORMS = {
    "print": re.compile(r"\bprint\s*\("),
    "stdout write": re.compile(r"\bsys\.stdout\.(?:buffer\.)?write\s*\("),
    "stderr write": re.compile(r"\bsys\.stderr\.(?:buffer\.)?write\s*\("),
}
_SCREEN_WRITERS = frozenset({"emit_line", "write_stdout", "write_stderr"})


def _source_files() -> list[Path]:
    return [
        path
        for root in (_ROOT / "src/openai_responses_proxy", _ROOT / "tools")
        for path in sorted(root.rglob("*.py"))
        if not path.name.startswith("test_") and path.name != "conftest.py"
    ]


def _callee_name(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return ""


def _compact_json_screen_offenders(source: str, filename: str = "<memory>") -> list[str]:
    """Return every screen-writer call that writes a compact ``json.dumps`` document."""
    offenders: list[str] = []
    for node in ast.walk(ast.parse(source, filename=filename)):
        if not isinstance(node, ast.Call) or _callee_name(node.func) not in _SCREEN_WRITERS:
            continue
        for argument in node.args:
            if not isinstance(argument, ast.Call) or _callee_name(argument.func) != "dumps":
                continue
            owner = argument.func.value if isinstance(argument.func, ast.Attribute) else None
            if not (isinstance(owner, ast.Name) and owner.id == "json"):
                continue
            if not any(keyword.arg == "indent" for keyword in argument.keywords):
                offenders.append(f"{filename}:{argument.lineno}")
    return offenders


def test_write_stdout_and_write_stderr_write_and_flush_the_current_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    writers = (
        ("write_stdout", presentation.write_stdout),
        ("write_stderr", presentation.write_stderr),
    )
    for name, function in writers:
        stream = _Recorder()
        monkeypatch.setattr(sys, "stdout" if name == "write_stdout" else "stderr", stream)
        other = _Recorder()
        monkeypatch.setattr(sys, "stderr" if name == "write_stdout" else "stdout", other)
        function("one line\n")
        assert stream.written == ["one line\n"]
        assert stream.flushes == 1
        assert other.written == []


def test_emit_line_appends_one_newline(capsys: pytest.CaptureFixture[str]) -> None:
    presentation.emit_line("release age filled: uv.toml")
    captured = capsys.readouterr()
    assert captured.out == "release age filled: uv.toml\n"
    assert captured.err == ""


def test_render_document_is_one_indented_object_with_sorted_keys_and_one_trailing_newline() -> None:
    document = {"z": 1, "a": {"y": [1, 2], "b": True}}
    expected = (
        '{\n  "a": {\n    "b": true,\n    "y": [\n      1,\n      2\n    ]\n  },\n  "z": 1\n}\n'
    )
    assert presentation.render_document(document) == expected
    assert json.loads(presentation.render_document(document)) == document


def test_emit_document_writes_the_indented_document_to_stdout(
    capsys: pytest.CaptureFixture[str],
) -> None:
    presentation.emit_document({"ok": True, "gaps": []})
    captured = capsys.readouterr()
    assert captured.out == '{\n  "gaps": [],\n  "ok": true\n}\n'
    assert captured.err == ""


def test_cli_json_result_is_an_indented_document(*, mocker: MockerFixture) -> None:
    evidence = {
        "state": "running",
        "detail": "healthy",
        "release": "2.0.8",
        "payload_integrity": {"ok": True, "detail": "verified"},
        "service": "running",
        "listener_pids": [321],
        "runtime": {"pid": 321, "accepting": True},
        "payload_transaction": None,
        "command": {
            "path": "/commands/openai-responses-proxy",
            "state": "owned",
            "kind": "symlink",
        },
    }
    mocker.patch.object(application.control, "status", return_value=evidence)
    result = outcome.admit("status", evidence)

    code, stdout, stderr = invoke("status", "--json")

    assert code == 0
    assert stderr == ""
    assert stdout == presentation.render_document({**result.evidence, "next": result.next_command})
    assert json.loads(stdout)["state"] == "running"


def test_cli_failure_json_on_stderr_is_one_indented_error_document(
    capsys: pytest.CaptureFixture[str],
) -> None:
    application._render(outcome.Failure("internal_error", "failed", "next"), as_json=True)
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == (
        '{\n  "error": {\n    "code": "internal_error",\n    "message": "failed",\n'
        '    "next": "next"\n  }\n}\n'
    )


def test_compact_json_written_to_a_screen_writer_is_refused() -> None:
    offending = "presentation.emit_line(json.dumps(report, sort_keys=True))\n"
    allowed = "presentation.write_stdout(json.dumps(report, indent=2, sort_keys=True) + '\\n')\n"
    assert _compact_json_screen_offenders(offending) == ["<memory>:1"]
    assert _compact_json_screen_offenders(allowed) == []


def test_product_and_tool_sources_never_write_the_screen_directly() -> None:
    offenders = []
    for path in _source_files():
        text = path.read_text(encoding="utf-8")
        relative = path.relative_to(_ROOT).as_posix()
        pattern_name = [name for name, pattern in _SCREEN_FORMS.items() if pattern.search(text)]
        if pattern_name:
            offenders.append(f"{relative}: {', '.join(pattern_name)}")
        offenders.extend(_compact_json_screen_offenders(text, relative))
    assert offenders == []


class _Recorder:
    def __init__(self) -> None:
        self.written: list[str] = []
        self.flushes = 0

    def write(self, text: str) -> int:
        self.written.append(text)
        return len(text)

    def flush(self) -> None:
        self.flushes += 1
