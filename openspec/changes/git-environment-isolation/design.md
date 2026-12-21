# Design

## Context

`tools/git_environment.py` holds two Git subprocess environment policies:

- `isolated_config_environment()`: `os.environ` plus `_CONFIG_ISOLATION` (`GIT_CONFIG_GLOBAL`
  and `GIT_CONFIG_NOSYSTEM`), keeping every inherited `GIT_*` variable. Its callers are
  `tools/forge/audit.py` and four test modules (`tests/forge/test_audit.py`,
  `tests/forge/workflows/test_release.py`, `tests/quality/test_policy.py`,
  `tests/release/history/test_provenance.py`).
- `isolated_repository_environment()`: the host environment without any `GIT_*` key plus
  `_CONFIG_ISOLATION`, with optional overrides. `immutable_remote_proof_environment()` is that
  function with `_IMMUTABLE_REMOTE_PROOF`. The quality fixtures test
  `tests/quality/repository/test_git_fixtures.py` already proves the stripping for
  `tests/quality/fixtures.py::git`.

The `supply-ci-engineering` Change (2026-12-20, archived) fixed the quality fixture and the
immutable remote proof and recorded that the other five callers still inherit `GIT_*`. A Git
hook runs with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` set; a subprocess that keeps them
ignores its `-C` or `cwd` and acts on the hook's repository.

## Goals / Non-Goals

- Goal: every repository Git subprocess environment strips inherited `GIT_*` state, through one
  policy in `tools/git_environment.py`.
- Goal: a regression test proves `tools/forge/audit.py` ignores inherited `GIT_DIR`,
  `GIT_WORK_TREE` and `GIT_INDEX_FILE`, and the ownership test states the closed set of
  consumers.
- Non-Goal: moving the host-side session helpers (`land.sh`, `queue-prove.sh`, `session.sh` and
  their siblings under the ignored `build/runtime/work/`) into the tracked repository (D3).
- Non-Goal: changing `immutable_remote_proof_environment()` or its `_IMMUTABLE_REMOTE_PROOF`
  entries.

## Decisions

### D1 — One policy, replace then delete

The five callers switch to `isolated_repository_environment()`; `isolated_config_environment()`
is deleted. `_CONFIG_ISOLATION` stays the single source of the personal-config isolation both
functions share, so no policy is duplicated. `tests/release/test_metadata.py`'s token test still
finds `"GIT_CONFIG_GLOBAL": os.devnull` and `"GIT_CONFIG_NOSYSTEM": "1"` once and is unchanged.

### D2 — Closed consumer contract in the ownership test

`tests/quality/repository/test_imports.py::test_git_subprocess_isolation_has_one_semantic_owner`
is rewritten as a positive contract: it parses every `from tools.git_environment import ...` in
`src/`, `tools/` and `tests/` and asserts the complete imported-name set is
`{isolated_repository_environment, immutable_remote_proof_environment}`, and asserts each
consumer file is in the named closed list for that name (the two functions and their consumers).
It does not stack absences.

### D3 — Session helpers stay host-local

The scripts under `build/runtime/work/issuer-boundary-design/scripts/` encode the host
admission queue protocol and the keeper's START/DONE reporting, which `agentic-workstation-notes`
owns; the repository does not own host queues. They stay untracked in this Change.

## Risks / Trade-offs

- A caller that runs from a Git hook environment no longer sees the hook's `GIT_DIR`; that is
  the intended repair. No repository consumer relies on inherited `GIT_*` state; every caller
  passes explicit repository paths and `-C`/`cwd` roots.
- A test that deliberately sets `GIT_*` and expects it to reach the subprocess would now fail;
  the quality inventory and orchestration tests run without such a variable and are re-run after
  the change.

## Verification

- Focused tests: `test_git_fixtures.py`, the new forge audit inherited-state regression,
  `test_imports.py`, `tests/forge/test_audit.py`, `tests/forge/workflows/test_release.py`,
  `tests/quality/test_policy.py`, `tests/release/history/test_provenance.py`,
  `tests/release/test_metadata.py`.
- `ruff check`, `ruff format --check`, `mise run quick`, `openspec validate --all --strict`, the
  ETHOS full proof, and hosted CI after landing.
