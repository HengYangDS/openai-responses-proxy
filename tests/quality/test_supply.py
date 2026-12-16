"""The supply reading the close refresh acts on, and the offline check that requires it."""

from __future__ import annotations

import datetime as dt
import json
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


def test_a_reading_taken_after_the_change_day_began_holds(tmp_path: Path) -> None:
    """A Change dates itself by a bare local day, so a reading later that day is not older."""
    root = _root(tmp_path)
    change = root / "openspec/changes/one"
    change.mkdir()
    (change / ".openspec.yaml").write_text(
        "schema: spec-driven\ncreated: 2026-12-11\n", encoding="utf-8"
    )
    assert supply.gaps(root, _reading(root, read_at="2026-12-10T19:26:44+00:00")) == ()


def test_a_reading_without_a_zone_is_read_as_utc(tmp_path: Path) -> None:
    """A hand-written reading without an offset is compared as UTC against an active Change."""
    root = _root(tmp_path)
    change = root / "openspec/changes/one"
    change.mkdir()
    (change / ".openspec.yaml").write_text(
        "schema: spec-driven\ncreated: 2026-12-11\n", encoding="utf-8"
    )
    assert supply.gaps(root, _reading(root, read_at="2026-12-10T19:26:44")) == ()


def test_the_repository_reading_holds() -> None:
    """The gate: this repository's reading agrees with its declarations and every active Change."""
    assert supply.gaps(ROOT) == ()


def _answer(value: object) -> object:
    """A stub that answers every call with one value."""

    def stub(*_args: object, **_kwargs: object) -> object:
        return value

    return stub


def _by_pin(values: dict[str, dict[str, dt.datetime]]) -> object:
    """A stub that answers one published set per pin, with `*` as the fallback."""

    def stub(pin: str, _version: str, _source: str) -> object:
        return values.get(pin, values["*"])

    return stub


def test_an_active_change_is_dated_by_its_metadata(tmp_path: Path) -> None:
    root = _root(tmp_path)
    dated = root / "openspec/changes/one"
    dated.mkdir()
    (dated / ".openspec.yaml").write_text(
        "schema: spec-driven\ncreated: 2026-12-11\n", encoding="utf-8"
    )
    undated = root / "openspec/changes/two"
    undated.mkdir()
    (undated / ".openspec.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
    (root / "openspec/changes/archive/.openspec.yaml").write_text(
        "created: 2026-12-01\n", encoding="utf-8"
    )
    assert supply.active_changes(root) == {"one": dt.date(2026, 12, 11)}


def test_a_pin_with_no_stable_release_is_held_not_moved() -> None:
    row = supply._row(
        pin="HengYangDS/ethos",
        current="0.2.0-beta.14",
        releases={"0.2.0-beta.14": dt.datetime(2026, 12, 1, tzinfo=dt.UTC)},
        source="mise github:HengYangDS/ethos",
        age=dt.timedelta(hours=24),
        now=dt.datetime(2026, 12, 10, tzinfo=dt.UTC),
    )
    assert row["move"] is False
    assert row["held"] is True
    assert row["note"] == "no stable release read"


def _model_root(tmp_path: Path) -> Path:
    """A root whose CI model pins the GitLab Mise image by digest."""
    root = _root(tmp_path)
    (root / ".config/ci/graph/toolchains.cue").write_text(
        f'"actions/checkout@{COMMIT}" // v7.0.1\n'
        f'gitlabMiseImage: "ghcr.io/jdx/mise:2026.12.5-debian@sha256:{"b" * 64}"\n',
        encoding="utf-8",
    )
    return root


def _reading_sources(monkeypatch: pytest.MonkeyPatch, guest: tuple[str, str]) -> None:
    """Bind the reader's own sources so `reading` runs without a network or a guest."""
    published = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(
        supply.sources,
        "releases",
        _by_pin(
            {
                "jdx/mise": {"2026.12.5": published, "2026.12.6": published},
                "*": {"1.0.0": published},
            }
        ),
    )
    monkeypatch.setattr(supply.sources, "digest_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "lock_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "guest_mise", _answer(guest))


def test_reading_holds_the_image_mise_to_the_runner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _model_root(tmp_path)
    _reading_sources(monkeypatch, ("2026.12.5", ""))
    recorded = supply.reading(root)
    assert recorded["schema_version"] == supply.SCHEMA_VERSION
    assert recorded["age"] == str(supply.declared_age(root))
    rows = recorded["rows"]
    assert isinstance(rows, list)
    held = next(row for row in rows if row["pin"] == "jdx/mise")
    assert held["move"] is False
    assert held["held"] is True
    assert "runner runs 2026.12.5" in str(held["runner_error"])


def test_reading_holds_the_image_when_no_runner_can_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _model_root(tmp_path)
    _reading_sources(monkeypatch, ("", "guest absent"))
    rows = supply.reading(root)["rows"]
    assert isinstance(rows, list)
    held = next(row for row in rows if row["pin"] == "jdx/mise")
    assert held["move"] is False
    assert held["runner_error"] == "guest absent"


def _with_hold(root: Path, body: str) -> Path:
    """A root whose supply policy holds the pins the body names."""
    path = root / supply.HOLD_POLICY
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return root


def test_a_held_pin_records_its_release_and_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _with_hold(_root(tmp_path), '[hold]\nalpha = "the platform cannot run it"\n')
    published = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(
        supply.sources,
        "releases",
        _by_pin({"alpha": {"1.0.0": published, "1.1.0": published}, "*": {"1.0.0": published}}),
    )
    monkeypatch.setattr(supply.sources, "digest_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "lock_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "guest_mise", _answer(("", "")))
    recorded = supply.reading(root)
    rows = recorded["rows"]
    assert isinstance(rows, list)
    held = next(row for row in rows if row["pin"] == "alpha")
    assert held["move"] is False
    assert held["held"] is True
    assert held["admitted"] == "1.1.0"
    assert held["hold"] == "the platform cannot run it"
    assert recorded["moves"] == 0


def test_the_reading_names_no_local_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = _root(tmp_path)
    published = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(
        supply.sources,
        "releases",
        _by_pin({"alpha": {"1.0.0": published}, "*": {"1.0.0": published}}),
    )
    monkeypatch.setattr(supply.sources, "digest_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "lock_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "guest_mise", _answer(("", "")))

    recorded = supply.reading(root)

    assert str(root) not in json.dumps(recorded)


def test_a_hold_that_names_no_declared_pin_is_a_gap(tmp_path: Path) -> None:
    root = _with_hold(_root(tmp_path), '[hold]\nmissing = "why"\n')
    assert supply.gaps(root, _reading(root)) == ("supply_hold_unknown:missing",)


def test_a_hold_without_a_reason_is_a_gap(tmp_path: Path) -> None:
    root = _with_hold(_root(tmp_path), '[hold]\nalpha = ""\n')
    assert supply.gaps(root, _reading(root)) == ("supply_hold_reason_missing:alpha",)


def test_a_reading_that_does_not_record_a_hold_is_a_gap(tmp_path: Path) -> None:
    root = _with_hold(_root(tmp_path), '[hold]\nalpha = "why"\n')
    assert supply.gaps(root, _reading(root)) == ("supply_reading_hold:alpha",)


def test_a_hold_policy_of_another_shape_is_refused(tmp_path: Path) -> None:
    root = _with_hold(_root(tmp_path), 'hold = "alpha"\n')
    with pytest.raises(supply.SupplyError, match="supply_hold_policy"):
        supply.holds(root)


def test_an_unreadable_reading_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    target = root / supply.READING
    target.parent.mkdir(parents=True)
    target.write_text("{not json", encoding="utf-8")
    assert supply.gaps(root) == (f"supply_reading_unreadable:{supply.READING}",)


def test_a_reading_of_another_shape_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    target = root / supply.READING
    target.parent.mkdir(parents=True)
    target.write_text("[]", encoding="utf-8")
    assert supply.gaps(root) == (f"supply_reading_rows:{supply.READING}",)


def test_a_reading_of_another_schema_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    recorded["schema_version"] = 0
    assert supply.gaps(root, recorded) == ("supply_reading_schema:0",)


def test_a_reading_of_another_age_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    recorded["age"] = "1 day"
    (gap,) = supply.gaps(root, recorded)
    assert gap.startswith("supply_reading_age:1 day!=")


def test_a_reading_without_rows_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    recorded["rows"] = {}
    assert supply.gaps(root, recorded) == (f"supply_reading_rows:{supply.READING}",)


def test_a_row_error_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    rows = recorded["rows"]
    assert isinstance(rows, list)
    rows[0]["error"] = "no registry rule"
    assert supply.gaps(root, recorded) == ("supply_reading_error:alpha:no registry rule",)


def test_a_reading_without_a_time_is_named(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    del recorded["read_at"]
    assert supply.gaps(root, recorded) == (f"supply_reading_read_at:{supply.READING}",)


def test_the_report_names_each_move_and_error(capsys: pytest.CaptureFixture[str]) -> None:
    supply._report(
        [
            {
                "pin": "alpha",
                "current": "1.0",
                "admitted": "1.1",
                "source": "pyproject",
                "move": True,
            },
            {"pin": "uv.lock", "source": "lock", "move": True, "lock_moves": ["a", "b"]},
            {"pin": "ethos", "error": "no stable release read"},
        ]
    )
    printed = capsys.readouterr().out
    assert "MOVE  alpha  1.0 -> 1.1  (pyproject)" in printed
    assert "MOVE  uv.lock  2 lock entr(y/ies)  (lock)" in printed
    assert "ERROR ethos  no stable release read" in printed


def test_the_report_names_each_held_row(capsys: pytest.CaptureFixture[str]) -> None:
    supply._report(
        [
            {
                "pin": "python",
                "current": "3.14.10",
                "admitted": "3.14.11",
                "move": False,
                "held": True,
                "hold": "the image ships 3.14.10",
            }
        ]
    )
    printed = capsys.readouterr().out
    assert "HOLD  python  3.14.10 (admitted 3.14.11)  the image ships 3.14.10" in printed


def test_the_report_counts_what_it_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    recorded["moves"] = 1
    monkeypatch.setattr(supply, "reading", _answer(recorded))
    assert supply.report(root) == 1
    assert "1 move(s) due" in capsys.readouterr().out


def test_the_report_refuses_a_reading_without_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    recorded["rows"] = {}
    monkeypatch.setattr(supply, "reading", _answer(recorded))
    with pytest.raises(supply.SupplyError, match="supply_reading_rows"):
        supply.report(root)
    with pytest.raises(supply.SupplyError, match="supply_reading_rows"):
        supply.write(root)


def test_the_write_records_the_reading(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    monkeypatch.setattr(supply, "reading", _answer(recorded))
    assert supply.write(root) == 0
    loaded = json.loads((root / supply.READING).read_text(encoding="utf-8"))
    assert loaded["rows"] == recorded["rows"]


def test_the_write_uses_the_layout_the_formatter_accepts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Compare the written layout with the formatter's.

    The source-format gate lays this file out with Prettier, which for this document is
    json.dumps(indent=2); four landings wrote indent=1 and reformatted the reading by hand.
    """
    root = _root(tmp_path)
    recorded = _reading(root)
    monkeypatch.setattr(supply, "reading", _answer(recorded))
    assert supply.write(root) == 0
    written = (root / supply.READING).read_text(encoding="utf-8")
    assert written == json.dumps(recorded, indent=2) + "\n"


def test_the_check_prints_each_gap(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _root(tmp_path)
    assert supply.check(root) == 1
    assert f"supply_reading_missing:{supply.READING}" in capsys.readouterr().out


def test_the_command_answers_a_missing_reading(tmp_path: Path) -> None:
    root = _root(tmp_path)
    with pytest.raises(SystemExit):
        supply.main(("check", "--root", str(root)))


def test_a_pin_without_a_registry_rule_is_a_row_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _root(tmp_path)
    monkeypatch.setattr(supply.sources, "releases", _answer(None))
    monkeypatch.setattr(supply.sources, "digest_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "lock_rows", _answer([]))
    monkeypatch.setattr(supply.sources, "guest_mise", _answer(("", "")))
    rows = supply.reading(root)["rows"]
    assert isinstance(rows, list)
    assert {row["error"] for row in rows} == {"no registry rule"}


def test_a_row_of_another_shape_is_skipped(tmp_path: Path) -> None:
    root = _root(tmp_path)
    recorded = _reading(root)
    rows = recorded["rows"]
    assert isinstance(rows, list)
    rows.append("not a row")
    assert supply.gaps(root, recorded) == ()


def test_the_command_answers_a_reading_that_holds(tmp_path: Path) -> None:
    root = _root(tmp_path)
    target = root / supply.READING
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(_reading(root)), encoding="utf-8")
    assert supply.main(("check", "--root", str(root))) is None
