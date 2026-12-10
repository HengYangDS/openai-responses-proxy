"""The supply reading the close refresh acts on, and the offline check that requires it."""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

import pytest

from tests.quality.fixtures import ROOT
from tools.quality import supply

if TYPE_CHECKING:
    from pathlib import Path

COMMIT = "a" * 40
READ_AT = "2026-12-10T00:00:00+00:00"


def _root(root: Path, *, age: str = "24h") -> Path:
    """A minimal repository whose four declarations each hold one pin."""
    (root / "pyproject.toml").write_text(
        '[project]\nname = "product"\nversion = "1"\ndependencies = ["alpha==1.0.0"]\n'
        '[dependency-groups]\nchecks = ["beta==2.0.0"]\n',
        encoding="utf-8",
    )
    (root / "package.json").write_text('{"devDependencies": {"gamma": "3.0.0"}}', encoding="utf-8")
    (root / ".config/mise").mkdir(parents=True, exist_ok=True)
    (root / ".config/mise/config.toml").write_text(
        f'[settings]\nminimum_release_age = "{age}"\n[tools]\nnode = "26.15.0"\n', encoding="utf-8"
    )
    (root / ".config/ci/graph").mkdir(parents=True, exist_ok=True)
    (root / ".config/ci/graph/toolchains.cue").write_text(
        f'"actions/checkout@{COMMIT}" // v7.0.1\n', encoding="utf-8"
    )
    (root / "openspec/changes/archive").mkdir(parents=True, exist_ok=True)
    return root


def _reading(root: Path, **changes: object) -> dict[str, object]:
    """A recorded reading that agrees with the declarations unless a test changes it."""
    recorded: dict[str, object] = {
        "schema_version": 1,
        "read_at": READ_AT,
        "age": str(supply.declared_age(root)),
        "rows": [
            {"pin": declared.pin, "current": declared.current, "source": declared.source}
            for declared in supply.declarations(root)
        ],
        "moves": 0,
        "held": 0,
    }
    recorded.update(changes)
    return recorded


def test_declarations_come_from_their_own_files(tmp_path: Path) -> None:
    found = supply.declarations(_root(tmp_path))
    assert [(declared.pin, declared.current) for declared in found] == [
        ("alpha", "1.0.0"),
        ("beta", "2.0.0"),
        ("gamma", "3.0.0"),
        ("node", "26.15.0"),
        ("actions/checkout", "7.0.1"),
    ]


def test_the_age_is_the_declaration_plus_renovates_buffer(tmp_path: Path) -> None:
    assert supply.declared_age(_root(tmp_path, age="24h")) == dt.timedelta(hours=24, minutes=30)
    assert supply.declared_age(_root(tmp_path, age="0h")) == dt.timedelta(minutes=30)


def test_a_declaration_in_another_unit_is_refused(tmp_path: Path) -> None:
    with pytest.raises(supply.SupplyError, match="supply_age_not_declared"):
        supply.declared_age(_root(tmp_path, age="1d"))


def test_a_missing_reading_is_named_with_its_path(tmp_path: Path) -> None:
    assert supply.gaps(_root(tmp_path)) == (f"supply_reading_missing:{supply.READING}",)


def test_a_pin_that_moved_without_a_read_fails(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    rows = recorded["rows"]
    assert isinstance(rows, list)
    rows[0]["current"] = "0.9.0"
    assert supply.gaps(root, recorded) == (
        "supply_reading_stale:alpha:1.0.0:pyproject.toml [project]",
    )


def test_a_recorded_move_that_was_not_applied_fails(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    rows = recorded["rows"]
    assert isinstance(rows, list)
    rows[1]["move"] = True
    assert supply.gaps(root, recorded) == ("supply_reading_unapplied:beta",)


def test_a_reading_older_than_an_active_change_fails(tmp_path: Path) -> None:
    root = _root(tmp_path)
    change = root / "openspec/changes/one"
    change.mkdir()
    (change / ".openspec.yaml").write_text(
        "schema: spec-driven\ncreated: 2026-12-11\n", encoding="utf-8"
    )
    assert supply.gaps(root, _reading(root)) == (
        "supply_reading_predates:one:2026-12-10T00:00:00+00:00",
    )


def test_the_repository_reading_holds() -> None:
    """The gate: this repository's reading agrees with its declarations and every active Change."""
    assert supply.gaps(ROOT) == ()
