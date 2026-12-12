"""Typed workflow parsing and scalar admission shared by Forge contracts."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

import yaml

from tests.quality.fixtures import ROOT

if TYPE_CHECKING:
    from pathlib import Path


def _load_yaml(path: Path) -> dict[str, object]:
    """Load one workflow while preserving GitHub's literal ``on`` key."""

    class WorkflowLoader(yaml.SafeLoader):
        pass

    for key, resolvers in tuple(WorkflowLoader.yaml_implicit_resolvers.items()):
        WorkflowLoader.yaml_implicit_resolvers[key] = [
            resolver for resolver in resolvers if resolver[0] != "tag:yaml.org,2002:bool"
        ]
    data = yaml.load(path.read_text(encoding="utf-8"), Loader=WorkflowLoader)
    assert isinstance(data, dict)
    assert all(isinstance(key, str) for key in data)
    return {str(key): value for key, value in data.items()}


def _mapping(value: object) -> Mapping[str, object]:
    """Narrow one parsed workflow mapping for typed contract assertions."""
    assert isinstance(value, Mapping)
    assert all(isinstance(key, str) for key in value)
    return {str(key): item for key, item in value.items()}


def _sequence(value: object) -> list[object]:
    """Narrow one parsed workflow sequence."""
    assert isinstance(value, list)
    return list(value)


def _strings(value: object) -> list[str]:
    """Narrow one parsed workflow string sequence."""
    values = _sequence(value)
    assert all(isinstance(item, str) for item in values)
    return [item for item in values if isinstance(item, str)]


def _string(value: object) -> str:
    """Narrow one parsed workflow scalar to a string."""
    assert isinstance(value, str)
    return value


PREREQUISITE_STEP = "Provide native ETHOS Linux prerequisites"


def _prerequisite_commands() -> dict[str, str]:
    """Return the ETHOS Linux prerequisite command exactly as each peer projects it."""
    github = _mapping(_load_yaml(ROOT / ".github/workflows/verify.yml")["jobs"])
    steps = [_mapping(step) for step in _sequence(_mapping(github["commit-admission"])["steps"])]
    (step,) = [step for step in steps if step.get("name") == PREREQUISITE_STEP]
    gitlab = _load_yaml(ROOT / ".gitlab-ci.yml")
    (command,) = {
        _strings(_mapping(gitlab[name])["before_script"])[2]
        for name in ("commit-admission", "commit-admission-accepted")
    }
    return {"github": _string(step["run"]), "gitlab": command}
