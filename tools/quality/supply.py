"""Read every declared pin, resolve its releases, and name the ones past the release age.

The declarations are the only authority for what is pinned: `pyproject.toml`, `package.json`,
`.config/mise/config.toml` and `.config/ci/graph/toolchains.cue`, and
`.config/checks/supply/policy.toml` holds a pin whose admitted release cannot run where the
repository's own jobs run. The age is the one Mise declares,
plus the buffer Renovate adds to a proposal. `report` answers what is due now, `write` records the
reading that a Change's close refresh acts on, and `check` answers offline whether the recorded
reading still matches the declarations.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from cyclopts import App

from openai_responses_proxy.cli import presentation
from tools.quality import supply_sources as sources
from tools.quality.supply_sources import GITHUB_TOOLS
from tools.quality.supply_sources import when

if TYPE_CHECKING:
    from collections.abc import Iterable

ROOT = Path(__file__).resolve().parents[2]
READING = "docs/evidence/supply-reading.json"
DECLARATION = ".config/mise/config.toml"
HOLD_POLICY = ".config/checks/supply/policy.toml"
CHANGES = "openspec/changes"
# The files whose image pins carry a digest that a same-tag rebuild can move.
IMAGE_SOURCES = (
    ".config/ci/graph/toolchains.cue",
    DECLARATION,
)
SCHEMA_VERSION = 1
# Renovate holds a proposal for its default buffer past the declared age too, so the reader adds it.
_BUFFER = dt.timedelta(minutes=30)
_STABLE = re.compile(r"^\d+(\.\d+)*$")
_DECLARED_AGE = re.compile(r"(\d+)h")
_CREATED = re.compile(r"^created:\s*(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


class SupplyError(RuntimeError):
    """The age is not declared, a declaration is unreadable, or a reading cannot be read."""


@dataclass(frozen=True)
class Declared:
    """One pin and the file that declares it."""

    pin: str
    current: str
    source: str


def bare(version: str) -> str:
    """A pin or tag without its prefix: everything before the first digit."""
    return re.sub(r"^[^0-9]*", "", version.strip())


def key(version: str) -> tuple[tuple[int, ...], bool]:
    """A version's place among releases: its numbers, a pre-release below its release."""
    # shortcut: reads SemVer pins only; widen when a pin takes a PEP 440 suffix such as 1.0rc1.
    numbers, _, pre_release = version.partition("-")
    return tuple(int(part) for part in numbers.split(".")), not pre_release


def _settings(root: Path) -> dict[str, object]:
    document = tomllib.loads((root / DECLARATION).read_text(encoding="utf-8"))
    return cast("dict[str, object]", document.get("settings", {}))


def declared_age(root: Path = ROOT) -> dt.timedelta:
    """The age Mise declares plus Renovate's buffer: one declaration, in whole hours."""
    match = _DECLARED_AGE.fullmatch(str(_settings(root).get("minimum_release_age", "")))
    if match is None:
        raise SupplyError(f"supply_age_not_declared:{DECLARATION}")
    return dt.timedelta(hours=int(match.group(1))) + _BUFFER


def exempt_pins(root: Path = ROOT) -> frozenset[str]:
    """The pins that Mise's own list takes at publication, whatever the declared age."""
    names = _settings(root).get("minimum_release_age_excludes", [])
    return frozenset(GITHUB_TOOLS.get(str(name), str(name)) for name in cast("list[object]", names))


def declarations(root: Path = ROOT) -> list[Declared]:
    """Every declared pin, each from the file that owns it."""
    return [*_python_pins(root), *_node_pins(root), *_mise_pins(root), *_cue_pins(root)]


def _python_pins(root: Path) -> list[Declared]:
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    found = []
    for item in data.get("project", {}).get("dependencies", []):
        name, _, version = item.partition("==")
        found.append(Declared(name.strip(), version.strip(), "pyproject.toml [project]"))
    for group, items in data.get("dependency-groups", {}).items():
        for item in items:
            name, _, version = item.partition("==")
            if version:
                found.append(Declared(name.strip(), version.strip(), f"pyproject.toml [{group}]"))
    return found


def _node_pins(root: Path) -> list[Declared]:
    data = json.loads((root / "package.json").read_text(encoding="utf-8"))
    return [
        Declared(name, version, "package.json")
        for name, version in data.get("devDependencies", {}).items()
    ]


def _mise_pins(root: Path) -> list[Declared]:
    data = tomllib.loads((root / DECLARATION).read_text(encoding="utf-8"))
    found = []
    for name, version in data.get("tools", {}).items():
        pinned = version.get("version", "") if isinstance(version, dict) else version
        repository = GITHUB_TOOLS.get(str(name), str(name))
        found.append(Declared(repository, bare(str(pinned)), f"mise {name}"))
    image = str(data.get("vars", {}).get("renovate_image", ""))
    renovate = re.search(r"renovate:(\d+\.\d+\.\d+)@", image)
    if renovate:
        found.append(
            Declared("renovatebot/renovate", renovate.group(1), "mise vars.renovate_image")
        )
    return found


def _cue_pins(root: Path) -> list[Declared]:
    text = (root / ".config/ci/graph/toolchains.cue").read_text(encoding="utf-8")
    found = []
    for line in text.splitlines():
        use = re.search(r'"([\w.-]+/[\w.-]+)@[0-9a-f]{40}"\s*//\s*v?(\d+\.\d+\.\d+)', line)
        if use:
            found.append(Declared(use.group(1), use.group(2), "toolchains.cue githubActions"))
    mise = re.search(r'miseVersion:\s*"(\d+\.\d+\.\d+)"', text)
    if mise:
        found.append(Declared("jdx/mise", mise.group(1), "toolchains.cue miseVersion"))
    release = re.search(r'linuxImage:\s*"python:(\d+\.\d+\.\d+)-', text)
    if release:
        found.append(
            Declared("python-release-image", release.group(1), "toolchains.cue linuxImage")
        )
    return found


def holds(root: Path = ROOT) -> dict[str, str]:
    """Every declared hold: one pin, and the reason its admitted release cannot run."""
    path = root / HOLD_POLICY
    if not path.is_file():
        return {}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    declared = data.get("hold", {})
    if not isinstance(declared, dict):
        raise SupplyError(f"supply_hold_policy:{HOLD_POLICY}")
    return {str(pin): str(reason) for pin, reason in declared.items()}


def active_changes(root: Path = ROOT) -> dict[str, dt.date]:
    """Each active Change's creation date, from the YAML metadata OpenSpec writes."""
    found = {}
    for metadata in sorted((root / CHANGES).glob("*/.openspec.yaml")):
        if metadata.parent.name == "archive":
            continue
        match = _CREATED.search(metadata.read_text(encoding="utf-8"))
        if match:
            found[metadata.parent.name] = dt.date.fromisoformat(match.group(1))
    return found


def _row(
    *,
    pin: str,
    current: str,
    releases: dict[str, dt.datetime],
    source: str,
    age: dt.timedelta,
    now: dt.datetime,
) -> dict[str, object]:
    stable = {version: at for version, at in releases.items() if _STABLE.match(version)}
    if not stable:
        # A pin whose releases are all pre-releases has no stable release to move to.
        return {
            "pin": pin,
            "current": current,
            "source": source,
            "admitted": None,
            "newest": None,
            "move": False,
            "held": True,
            "note": "no stable release read",
        }
    newest = max(stable, key=key)
    aged = [version for version, at in stable.items() if now - at >= age]
    admitted = max(aged, key=key) if aged else None
    return {
        "pin": pin,
        "current": current,
        "source": source,
        "admitted": admitted,
        "admitted_at": stable[admitted].isoformat() if admitted is not None else None,
        "newest": newest,
        "newest_at": stable[newest].isoformat(),
        "move": admitted is not None and key(admitted) > key(current),
        "held": admitted is None or key(admitted) < key(newest),
    }


def _apply_holds(rows: Iterable[dict[str, object]], held: dict[str, str]) -> None:
    """Record each held pin's admitted release and reason instead of a move."""
    for row in rows:
        reason = held.get(str(row.get("pin")))
        if reason is None:
            continue
        row.update({"move": False, "held": True, "hold": reason})


def reading(root: Path = ROOT) -> dict[str, object]:
    """Read every declared input and return the reading, without writing it."""
    age, now = declared_age(root), dt.datetime.now(dt.UTC)
    exempt = exempt_pins(root)
    rows: list[dict[str, object]] = []
    for declared in declarations(root):
        pin, version = declared.pin, declared.current
        releases = sources.releases(pin, version, declared.source)
        if releases is None:
            rows.append(
                {
                    "pin": pin,
                    "current": version,
                    "source": declared.source,
                    "error": "no registry rule",
                }
            )
            continue
        rows.append(
            _row(
                pin=pin,
                current=version,
                releases=releases,
                source=declared.source,
                age=dt.timedelta(0) if pin in exempt else age,
                now=now,
            )
        )
    rows += sources.digest_rows(root, IMAGE_SOURCES)
    rows += sources.lock_rows(root)
    _apply_holds(rows, holds(root))
    return {
        "schema_version": SCHEMA_VERSION,
        "read_at": now.isoformat(),
        "age": str(age),
        "exempt": ", ".join(sorted(exempt)),
        "rows": rows,
        "moves": sum(1 for row in rows if row.get("move")),
        "held": sum(1 for row in rows if row.get("held")),
    }


def gaps(root: Path = ROOT, recorded: dict[str, object] | None = None) -> tuple[str, ...]:
    """What the recorded reading leaves unsatisfied, offline: absent, inconsistent, or stale."""
    path = root / READING
    document: dict[str, object]
    if recorded is not None:
        document = recorded
    else:
        if not path.is_file():
            return (f"supply_reading_missing:{READING}",)
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except OSError, json.JSONDecodeError:
            return (f"supply_reading_unreadable:{READING}",)
        if not isinstance(loaded, dict):
            return (f"supply_reading_rows:{READING}",)
        document = cast("dict[str, object]", loaded)
    errors = []
    if document.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"supply_reading_schema:{document.get('schema_version')}")
    expected = str(declared_age(root))
    if document.get("age") != expected:
        errors.append(f"supply_reading_age:{document.get('age')}!={expected}")
    exempt = ", ".join(sorted(exempt_pins(root)))
    if document.get("exempt") != exempt:
        errors.append(f"supply_reading_exempt:{document.get('exempt')}!={exempt}")
    rows = document.get("rows")
    if not isinstance(rows, list):
        return (*errors, f"supply_reading_rows:{READING}")
    present = {
        (str(row.get("pin")), str(row.get("current"))) for row in rows if isinstance(row, dict)
    }
    declared_pins = {declared.pin for declared in declarations(root)}
    held = holds(root)
    for pin, reason in held.items():
        if pin not in declared_pins:
            errors.append(f"supply_hold_unknown:{pin}")
        if not reason.strip():
            errors.append(f"supply_hold_reason_missing:{pin}")
    recorded_holds = {
        str(row.get("pin")): str(row.get("hold"))
        for row in rows
        if isinstance(row, dict) and row.get("hold")
    }
    errors.extend(
        f"supply_reading_hold:{pin}"
        for pin, reason in held.items()
        if pin in declared_pins and reason.strip() and recorded_holds.get(pin) != reason
    )
    errors.extend(
        f"supply_reading_stale:{declared.pin}:{declared.current}:{declared.source}"
        for declared in declarations(root)
        if (declared.pin, declared.current) not in present
    )
    for row in rows:
        if not isinstance(row, dict):
            continue
        if row.get("move"):
            errors.append(f"supply_reading_unapplied:{row.get('pin')}")
        if row.get("error"):
            errors.append(f"supply_reading_error:{row.get('pin')}:{row.get('error')}")
    read_at = document.get("read_at")
    if isinstance(read_at, str):
        read_time = when(read_at)
        if read_time.tzinfo is None:
            read_time = read_time.replace(tzinfo=dt.UTC)
        for change, created in active_changes(root).items():
            start = dt.datetime.combine(created, dt.time.min, tzinfo=dt.UTC)
            # A creation is a bare local date, so the earliest instant it can name is the start of
            # that day in the furthest-ahead zone. Comparing UTC dates instead demands a reading
            # from the future wherever the local day has begun and the UTC day has not, such as
            # before 08:00 at UTC+08.
            if read_time < start - dt.timedelta(hours=14):
                errors.append(f"supply_reading_predates:{change}:{read_at}")
    else:
        errors.append(f"supply_reading_read_at:{READING}")
    return tuple(errors)


def _report(rows: Iterable[dict[str, object]]) -> None:
    for row in rows:
        if row.get("move") and row.get("current"):
            presentation.emit_line(
                f"MOVE  {row.get('pin')}  {row.get('current')} -> {row.get('admitted')}"
                f"  ({row.get('source')})"
            )
        elif row.get("move"):
            moves = row.get("lock_moves")
            count = len(moves) if isinstance(moves, list) else 0
            presentation.emit_line(
                f"MOVE  {row.get('pin')}  {count} lock entr(y/ies)  ({row.get('source')})"
            )
        elif row.get("hold"):
            presentation.emit_line(
                f"HOLD  {row.get('pin')}  {row.get('current')}"
                f" (admitted {row.get('admitted')})  {row.get('hold')}"
            )
        elif row.get("error"):
            presentation.emit_line(f"ERROR {row.get('pin')}  {row.get('error')}")


def report(root: Path = ROOT) -> int:
    """Print what has passed the release age; nonzero while any move is due."""
    recorded = reading(root)
    rows = recorded["rows"]
    if not isinstance(rows, list):
        raise SupplyError("supply_reading_rows")
    _report(rows)
    presentation.emit_line(
        f"{recorded['moves']} move(s) due, {recorded['held']} held, {len(rows)} rows"
        f" read at {recorded['read_at']}"
    )
    return 1 if recorded["moves"] else 0


def write(root: Path = ROOT) -> int:
    """Record the reading that a Change's close refresh acts on."""
    recorded = reading(root)
    rows = recorded["rows"]
    if not isinstance(rows, list):
        raise SupplyError("supply_reading_rows")
    _report(rows)
    target = root / READING
    target.parent.mkdir(parents=True, exist_ok=True)
    # The source-format gate formats this file with Prettier, whose layout for this document is
    # json.dumps(indent=2): three landings wrote indent=1 and reformatted it by hand. The output is
    # compared with the formatter's in tests/quality/test_supply.py.
    target.write_text(json.dumps(recorded, indent=2) + "\n", encoding="utf-8")
    presentation.emit_line(f"recorded {len(rows)} rows to {READING} at {recorded['read_at']}")
    return 1 if recorded["moves"] else 0


def check(root: Path = ROOT) -> int:
    """Answer offline whether the recorded reading still holds; nonzero on any gap."""
    found = gaps(root)
    for gap in found:
        presentation.emit_line(gap)
    return 1 if found else 0


def main(argv: tuple[str, ...] | None = None) -> None:
    """Run the reader, the writer, or the offline check."""
    app = App(name=f"python -m {__package__}", help=__doc__, result_action="return_value")
    app.command(report, name="report")
    app.command(write, name="write")
    app.command(check, name="check")
    result = app(tuple(sys.argv[1:] if argv is None else argv))
    if result:
        raise SystemExit(result)


if __name__ == "__main__":
    main()
