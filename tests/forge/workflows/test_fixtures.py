"""Workflow YAML fixture isolation contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING

import yaml

from tests.forge.workflows.fixtures import _load_yaml

if TYPE_CHECKING:
    from pathlib import Path


def test_workflow_loader_keeps_boolean_resolvers_to_itself(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.yml"
    workflow.write_text("on: push\nflag: true\n", encoding="utf-8")

    loaded = _load_yaml(workflow)

    assert loaded["on"] == "push"
    assert yaml.safe_load("flag: true") == {"flag": True}
