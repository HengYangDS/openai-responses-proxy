# Design

## Context

`tools/git_environment.py` owns the environments of repository Git subprocesses.
`isolated_repository_environment()` returns the host environment without any `GIT_*` key, plus
`_CONFIG_ISOLATION` (`GIT_CONFIG_GLOBAL` and `GIT_CONFIG_NOSYSTEM`) and optional overrides;
`immutable_remote_proof_environment()` is that function with `_IMMUTABLE_REMOTE_PROOF`.

The `supply-ci-engineering` Change (2026-12-20, archived) added
`isolated_repository_environment()`, moved the quality fixtures and the immutable remote proof to
it, and left a second helper, `isolated_config_environment()`, which kept every inherited `GIT_*`
variable. Its five callers were `tools/forge/audit.py`, `tests/forge/test_audit.py`,
`tests/forge/workflows/test_release.py`, `tests/quality/test_policy.py` and
`tests/release/history/test_provenance.py`. Other repository Git subprocesses passed no `env=` at
all: `tools/quality/governance.py`, `tools/quality/repository/__main__.py`,
`tools/quality/repository/names.py`, `tools/quality/responsibilities.py`,
`tools/quality/text_layout.py`, `tools/release/metadata.py`, `tools/release/tag_signature.py`,
`tools/release/publication/github/observe.py`, `tools/release/publication/github/publish.py`,
and `tools/quality/python.py` which copied the stripping expression inline. A Git hook runs with
`GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` set; a subprocess that keeps them ignores its
`-C` or `cwd` and acts on the hook's repository. `tools/release/metadata.py::_git` showed the leak:
`tests/release/history/test_provenance.py` failed with an inherited `GIT_DIR`.

## Goals / Non-Goals

- Goal: every repository Git subprocess environment strips inherited `GIT_*` state, through the
  one policy in `tools/git_environment.py`.
- Goal: regression tests prove `tools/forge/audit.py` and `tools/release/metadata.py` ignore
  inherited `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE`; the ownership test states the closed
  set of consumers and refuses a literal `git` subprocess call without an isolated environment.
- Non-Goal: moving the host-side session helpers (`land.sh`, `queue-prove.sh`, `session.sh` and
  their siblings under the ignored `build/runtime/work/`) into the tracked repository (D3).
- Non-Goal: changing `immutable_remote_proof_environment()` or its `_IMMUTABLE_REMOTE_PROOF`
  entries.

## Decisions

### D1 — One policy, replace then delete

Every caller of `isolated_config_environment()` and every other Git subprocess call site switches
to `isolated_repository_environment()`; `isolated_config_environment()` is deleted.
`isolated_repository_environment()` is the one policy; `_CONFIG_ISOLATION` is its personal-config
source and `immutable_remote_proof_environment()` adds only its named overrides.
`tools/quality/python.py::source_manifest` calls the helper instead of repeating the stripping
expression.

### D2 — Closed consumer contract in the ownership test

`tests/quality/repository/test_imports.py::test_git_subprocess_isolation_has_one_semantic_owner`
is a positive contract: it parses every import of `tools.git_environment` in `src/`, `tools/`,
`tests/` and `noxfile.py`, and asserts the complete mapping from imported name to consumer files
is the two declared helpers and their named consumers. Another import form lands under a
`module` key and fails the equality. A second test,
`test_literal_git_subprocess_calls_pass_an_isolated_environment`, walks each AST scope and
requires every `subprocess` call whose command literal starts with `"git"` to pass `env=` from a
helper call or a name bound to one in an enclosing scope.

### D3 — Session helpers stay host-local

The scripts under `build/runtime/work/issuer-boundary-design/scripts/` encode the host
admission queue protocol and the keeper's START/DONE reporting, which `agentic-workstation-notes`
owns; the repository does not own host queues. They stay untracked in this Change.

### D4 — Operator transport settings are not inherited

The isolated environment drops every `GIT_*` variable, including transport and prompt settings
(`GIT_SSH_COMMAND`, `GIT_SSH`, `GIT_TERMINAL_PROMPT`). For the read-only parity audit
(`tools/forge/audit.py`) this means an SSH peer authenticates through `~/.ssh/config` or the
agent, the same rule `docs/guides/forge-operations.md` already states for the verifier; a
`GIT_SSH_COMMAND` export no longer applies, while a checkout-local `core.sshCommand` still does.
The parity-audit section states this. The subprocesses started through `_run` and `_output` in
`tools/release/publication/github/publish.py` likewise lose inherited `GIT_*` variables and keep
all other environment (for example `GH_TOKEN`); the `hosted.api_json` calls are unchanged.

## Risks / Trade-offs

- A caller that runs from a Git hook environment no longer sees the hook's `GIT_DIR`; that is
  the intended repair. No repository consumer relies on inherited `GIT_*` state; every caller
  passes explicit repository paths and `-C`/`cwd` roots.
- Operators who rely on `GIT_SSH_COMMAND` or `GIT_TERMINAL_PROMPT` for the parity audit see the
  inherited setting ignored (D4); the behaviour is documented in `forge-operations.md`.
- A test that deliberately sets `GIT_*` and expects it to reach the subprocess would now fail;
  the quality inventory and orchestration tests run without such a variable and are re-run after
  the change.

## Verification

- Focused tests: `test_git_fixtures.py`, the forge audit and release provenance inherited-state
  regressions, `test_imports.py`, `tests/forge/test_audit.py`, `tests/forge/workflows/test_release.py`,
  `tests/quality/test_policy.py`, `tests/quality/test_documentation.py`,
  `tests/quality/test_catch_all_boundaries.py`, `tests/quality/test_subprocess_text.py`,
  `tests/release/test_metadata.py`, `tests/release/test_tag_signature.py`,
  `tests/release/publication/test_git.py`, `tests/release/publication/github/test_publish.py`.
- `ruff check`, `ruff format --check`, `mise run quick`, `openspec validate --all --strict`, the
  ETHOS full proof, and hosted CI after landing.
