"""Import resolution, typing and Git environment ownership."""

from __future__ import annotations

import ast
import io
import tokenize
from typing import TYPE_CHECKING

from tests.quality.fixtures import ROOT

if TYPE_CHECKING:
    from pathlib import Path


class TestImportIntegrity:
    def test_python_data_models_do_not_escape_through_any(self) -> None:
        offenders = []
        for root in (ROOT / "src", ROOT / "tools", ROOT / "tests"):
            for path in root.rglob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                if any(
                    isinstance(node, ast.ImportFrom)
                    and node.module == "typing"
                    and any(alias.name == "Any" for alias in node.names)
                    for node in ast.walk(tree)
                ):
                    offenders.append(path.relative_to(ROOT).as_posix())
        assert offenders == []

    def test_product_and_tests_never_mutate_import_resolution_or_suppress_analysis(
        self,
    ) -> None:
        offenders = []
        for root in (ROOT / "tests",):
            for path in root.rglob("*.py"):
                source = path.read_text(encoding="utf-8")
                tree = ast.parse(source, filename=str(path))
                if any(
                    isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "sys"
                    and node.attr == "path"
                    for node in ast.walk(tree)
                ):
                    offenders.append(f"{path.relative_to(ROOT).as_posix()}:sys.path")
                comments = (
                    token.string
                    for token in tokenize.generate_tokens(io.StringIO(source).readline)
                    if token.type == tokenize.COMMENT
                )
                if any("noqa" in comment or "type: ignore" in comment for comment in comments):
                    offenders.append(f"{path.relative_to(ROOT).as_posix()}:suppression")
        assert offenders == []

    def test_git_subprocess_isolation_has_one_semantic_owner(self) -> None:
        owner = ROOT / "tools/git_environment.py"
        consumers = {
            "isolated_repository_environment": {
                "tools/forge/audit.py",
                "tools/quality/governance.py",
                "tools/quality/python.py",
                "tools/quality/repository/__main__.py",
                "tools/quality/repository/names.py",
                "tools/quality/responsibilities.py",
                "tools/quality/text_layout.py",
                "tools/release/metadata.py",
                "tools/release/publication/github/observe.py",
                "tools/release/publication/github/publish.py",
                "tools/release/tag_signature.py",
                "tests/forge/test_audit.py",
                "tests/forge/workflows/test_release.py",
                "tests/quality/fixtures.py",
                "tests/quality/test_catch_all_boundaries.py",
                "tests/quality/test_documentation.py",
                "tests/quality/test_policy.py",
                "tests/quality/test_subprocess_text.py",
                "tests/release/history/test_provenance.py",
                "tests/release/publication/github/test_publish.py",
                "tests/release/publication/test_git.py",
                "tests/release/test_metadata.py",
            },
            "immutable_remote_proof_environment": {
                "tools/release/publication/git.py",
                "tests/release/publication/test_git.py",
            },
        }
        found: dict[str, set[str]] = {}
        for path in self._python_sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            relative = path.relative_to(ROOT).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module == "tools.git_environment":
                    for alias in node.names:
                        found.setdefault(alias.name, set()).add(relative)
                elif isinstance(node, ast.ImportFrom) and node.module == "tools":
                    if any(alias.name == "git_environment" for alias in node.names):
                        found.setdefault("module", set()).add(relative)
                elif isinstance(node, ast.Import) and any(
                    alias.name == "tools.git_environment" for alias in node.names
                ):
                    found.setdefault("module", set()).add(relative)

        assert owner.is_file()
        assert owner.read_text(encoding="utf-8").count("GIT_CONFIG_NOSYSTEM") == 1
        assert found == consumers

    def test_literal_git_subprocess_calls_pass_an_isolated_environment(self) -> None:
        helpers = {"isolated_repository_environment", "immutable_remote_proof_environment"}
        calls = {"run", "check_output", "Popen", "check_call", "call"}
        offenders: list[str] = []

        def visit(node: ast.AST, isolated: set[str], *, root: bool = False) -> None:
            if not root and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                isolated = set(isolated)
            if (
                isinstance(node, ast.Assign)
                and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Name)
                and node.value.func.id in helpers
            ):
                isolated.update(
                    target.id for target in node.targets if isinstance(target, ast.Name)
                )
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "subprocess"
                and node.func.attr in calls
                and node.args
            ):
                first = node.args[0]
                if (
                    isinstance(first, (ast.Tuple, ast.List))
                    and first.elts
                    and isinstance(first.elts[0], ast.Constant)
                    and first.elts[0].value == "git"
                ):
                    env = next((k.value for k in node.keywords if k.arg == "env"), None)
                    if not (
                        (
                            isinstance(env, ast.Call)
                            and isinstance(env.func, ast.Name)
                            and env.func.id in helpers
                        )
                        or (isinstance(env, ast.Name) and env.id in isolated)
                    ):
                        offenders.append(f"{relative}:{node.lineno}")
            for child in ast.iter_child_nodes(node):
                visit(child, isolated)

        for path in self._python_sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            relative = path.relative_to(ROOT).as_posix()
            visit(tree, set(), root=True)
        assert offenders == []

    @staticmethod
    def _python_sources() -> list[Path]:
        return [
            *ROOT.joinpath("src").rglob("*.py"),
            *ROOT.joinpath("tools").rglob("*.py"),
            *ROOT.joinpath("tests").rglob("*.py"),
            ROOT / "noxfile.py",
        ]
