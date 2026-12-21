# Proposal

## Why

`tools/git_environment.py` owns the canonical environments of every repository Git subprocess.
One helper, `isolated_config_environment()`, sets only `GIT_CONFIG_GLOBAL` and
`GIT_CONFIG_NOSYSTEM` and keeps every inherited `GIT_*` variable. Git lets `GIT_DIR`,
`GIT_WORK_TREE` and `GIT_INDEX_FILE` override `-C`, so a subprocess started from a Git hook or
with those variables set operates on the wrong repository. The `supply-ci-engineering` Change
(2026-12-20) added `isolated_repository_environment()` (the host environment minus every `GIT_*`
key) and moved the quality fixtures and the immutable remote proof to it, and recorded that the
other callers of `isolated_config_environment` still inherit `GIT_*`:

- `tools/forge/audit.py`
- `tests/forge/test_audit.py`
- `tests/forge/workflows/test_release.py`
- `tests/quality/test_policy.py`
- `tests/release/history/test_provenance.py`

## What Changes

- The five callers use `isolated_repository_environment()`; the workflow fixture keeps its
  `GITHUB_WORKSPACE` override.
- `isolated_config_environment()` is removed from `tools/git_environment.py`, so the module
  states one isolation policy for Git subprocesses. `_CONFIG_ISOLATION` stays its shared source.
- `tests/quality/repository/test_imports.py` asserts the closed set: the names imported from
  `tools.git_environment` across `src/`, `tools/` and `tests/` are exactly
  `isolated_repository_environment` and `immutable_remote_proof_environment`, each with its
  named consumers.
- A regression test proves that `tools/forge/audit.py::command` ignores inherited `GIT_DIR`,
  `GIT_WORK_TREE` and `GIT_INDEX_FILE`, as the quality fixture test already does for its own
  helper.

Not breaking: no command grammar, output, exit code or Git result changes when no `GIT_*`
variable is inherited.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No bound capability spec owns the Git subprocess environment; the Change sets
`skip_specs: true`.

## Impact

- `tools/git_environment.py`
- `tools/forge/audit.py`
- `tests/forge/test_audit.py`
- `tests/forge/workflows/test_release.py`
- `tests/quality/test_policy.py`
- `tests/release/history/test_provenance.py`
- `tests/quality/repository/test_imports.py`
- Acceptance: the focused tests, `mise run quick`, ruff format, `openspec validate --all
  --strict`, the Change's full proof and hosted CI.
