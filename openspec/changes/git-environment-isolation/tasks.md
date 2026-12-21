# Tasks

## 1. Git subprocess environment isolation

- [x] 1.1 Write failing tests: in `tests/forge/test_audit.py` a test that sets inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` to a named repository and asserts `tools/forge/audit.py::command` still reads the fixture repository; in `tests/quality/repository/test_imports.py` rewrite the ownership test as the closed consumer set of `isolated_repository_environment` and `immutable_remote_proof_environment` and the absence of `isolated_config_environment` from the imported names. Done when the new tests fail for the inherited state and the current `isolated_config_environment` import (95352f8; red: audit read `named.txt`, ownership set named `isolated_config_environment` and missed four consumers).
- [x] 1.2 Replace `isolated_config_environment()` with `isolated_repository_environment()` in the five callers and delete `isolated_config_environment()` from `tools/git_environment.py` (D1, D2). Done when the focused suites pass and the ownership test passes (95352f8).
- [x] 1.3 Run `mise run quick`, `ruff format --check` and `ty`, and `openspec validate --all --strict`; confirm all pass. Done when all pass with no gap (quick 652 passed, 29 focused tests passed, ruff check and format clean, openspec 10 passed).
- [ ] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
