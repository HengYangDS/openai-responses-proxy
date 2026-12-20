# Tasks

## 1. Supply chain, CI and engineering system

- [x] 1.1 Write failing tests for: a native builder session whose first positional argument starts with `-` stops with an error before building the candidate, for both `release_asset`/`release` and `performance`; a workflow YAML load leaves `yaml.safe_load("flag: true")` parsing a boolean; a quality fixture Git commit ignores inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` and leaves the named repository unchanged. Done when the new tests fail for the documented reason and the unaffected suites pass.
- [x] 1.2 Implement D1–D6 in `noxfile.py`, `tests/forge/workflows/fixtures.py`, `tools/git_environment.py`, `tests/quality/fixtures.py`, `tests/quality/repository/test_imports.py`, `tests/release/publication/fixtures.py`, `docs/guides/forge-operations.md` and `docs/governance/evidence-policy.md`. Done when the focused suites pass.
- [x] 1.3 Run `mise run quick` and the formatting and type checks. Done when all pass.
- [x] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
