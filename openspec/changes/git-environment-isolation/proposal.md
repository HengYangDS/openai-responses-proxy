# Proposal

## Why

`tools/git_environment.py` owns the canonical environments of repository Git subprocesses. One
helper, `isolated_config_environment()`, set only `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_NOSYSTEM`
and kept every inherited `GIT_*` variable, and other Git subprocesses passed no environment at
all. Git lets `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` override `-C` or `cwd`, so a
subprocess started from a Git hook or with those variables set operates on the wrong repository:
`tools/release/metadata.py::_git` failed `tests/release/history/test_provenance.py` under an
inherited `GIT_DIR`. The `supply-ci-engineering` Change (2026-12-20) added
`isolated_repository_environment()` (the host environment minus every `GIT_*` key) and recorded
that the other callers still inherit `GIT_*`.

## What Changes

- Every repository Git subprocess call site uses `isolated_repository_environment()` (or
  `immutable_remote_proof_environment()` where it already did): `tools/forge/audit.py`,
  `tools/quality/governance.py`, `tools/quality/python.py` (its inline stripping expression is
  replaced), `tools/quality/repository/__main__.py`, `tools/quality/repository/names.py`,
  `tools/quality/responsibilities.py`, `tools/quality/text_layout.py`,
  `tools/release/metadata.py`, `tools/release/tag_signature.py`,
  `tools/release/publication/github/observe.py`,
  `tools/release/publication/github/publish.py`, and the test helpers that run Git.
- `isolated_config_environment()` is removed from `tools/git_environment.py`, so the module
  states one policy for Git subprocesses.
- `tests/quality/repository/test_imports.py` asserts the closed set: every import of
  `tools.git_environment` across `src/`, `tools/`, `tests/` and `noxfile.py` is one of the two
  helpers with its named consumers, and every literal `git` subprocess call passes an isolated
  environment.
- Regression tests prove `tools/forge/audit.py::command` and `tools/release/metadata.py::_git`
  ignore inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE`.
- The inherited environment drops operator transport settings such as `GIT_SSH_COMMAND` and
  `GIT_TERMINAL_PROMPT` for these tools; `docs/guides/forge-operations.md` states this for the
  read-only parity audit, as it already does for the verifier.

Not breaking: no command grammar, output, exit code or Git result changes when no `GIT_*`
variable is inherited.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No bound capability spec owns the Git subprocess environments this Change alters; the
quality-fixture requirement in `ci-diagnostics` is unchanged. The Change sets `skip_specs: true`.

## Impact

- `tools/git_environment.py`
- `tools/forge/audit.py`
- `tools/quality/governance.py`
- `tools/quality/python.py`
- `tools/quality/repository/__main__.py`
- `tools/quality/repository/names.py`
- `tools/quality/responsibilities.py`
- `tools/quality/text_layout.py`
- `tools/release/metadata.py`
- `tools/release/publication/github/observe.py`
- `tools/release/publication/github/publish.py`
- `tools/release/tag_signature.py`
- `docs/guides/forge-operations.md`
- Tests: `tests/forge/test_audit.py`, `tests/forge/workflows/test_release.py`,
  `tests/quality/fixtures.py`, `tests/quality/repository/test_imports.py`,
  `tests/quality/test_catch_all_boundaries.py`, `tests/quality/test_documentation.py`,
  `tests/quality/test_policy.py`, `tests/quality/test_subprocess_text.py`,
  `tests/release/history/test_provenance.py`, `tests/release/test_metadata.py`,
  `tests/release/publication/github/test_publish.py`, `tests/release/publication/test_git.py`.
- Acceptance: the focused tests, `mise run quick`, ruff format, `openspec validate --all
  --strict`, the Change's full proof and hosted CI.
