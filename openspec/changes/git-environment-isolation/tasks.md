# Tasks

## 1. Git subprocess environment isolation

- [x] 1.1 Write failing tests: in `tests/forge/test_audit.py` a test that sets inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` to a named repository and asserts `tools/forge/audit.py::command` still reads the fixture repository; in `tests/release/history/test_provenance.py` the same inherited-state regression for `tools/release/metadata.py::_git`; in `tests/quality/repository/test_imports.py` the ownership test as the closed consumer set of `isolated_repository_environment` and `immutable_remote_proof_environment`, and a guard that every literal `git` subprocess call passes an isolated environment. Done when the new tests fail for the inherited state and the current `isolated_config_environment` import (95352f8, 08380ce5; red: audit read `named.txt`, ownership set named `isolated_config_environment` and missed four consumers, release provenance failed under an inherited `GIT_DIR`).
- [x] 1.2 Every repository Git subprocess call site uses `isolated_repository_environment()` (or `immutable_remote_proof_environment()` where it already did), and `isolated_config_environment()` is deleted from `tools/git_environment.py`; `tools/quality/python.py` calls the helper instead of repeating the strip, `tools/quality/text_layout.py` runs as a module so its import resolves, and `noxfile.py` loads repository modules with the repository root importable (D1, D2). Done when the focused suites pass and the ownership and guard tests pass (95352f8, 08380ce5).
- [x] 1.3 Run `mise run quick`, `ruff format --check` and `ty`, and `openspec validate --all --strict`; confirm all pass. Done when all pass with no gap (quick 653 passed with `ty check`, ruff check and format clean, openspec 10 passed).
- [ ] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding (first review at 2fb43a6b; answers 08380ce5; re-check requested).

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
