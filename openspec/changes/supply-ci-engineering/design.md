# Design

## Context

The release, release-asset and performance Nox sessions build a native candidate
and read the caller's first positional argument as the output directory
(`noxfile.py::_verify_native_candidate`, `performance`,
`tools/release/construction.py::pack`). `_verify_native_candidate` already
restricts `posargs[1:]` to one optional `--basetemp=<path>` but never checks
`posargs[0]`, so a pytest option given first is taken as a path and the
acceptance run proceeds without it.

Repository fixtures share process state. `tests/forge/workflows/fixtures.py`
defines `WorkflowLoader(yaml.SafeLoader)` with no attribute of its own and
writes into `WorkflowLoader.yaml_implicit_resolvers`, which resolves to the
base class dictionary. `tests/quality/fixtures.py::git` runs `git -C <temp>`
with `isolated_config_environment()`, which sets only
`GIT_CONFIG_GLOBAL`/`GIT_CONFIG_NOSYSTEM` and keeps inherited `GIT_DIR`,
`GIT_WORK_TREE` and `GIT_INDEX_FILE`; Git lets those variables override `-C`.
`tools/git_environment.py` is the one owner of Git subprocess environments and
already strips `GIT_*` for the immutable remote proof.

## Goals / Non-Goals

- Goal: a native builder never mistakes an option for its output directory; a
  fixture's YAML or Git isolation never leaks into the process or the host's
  named repository; dead fixture code is removed; the Forge guide and evidence
  policy state the recorded rules.
- Non-goal: changing the Nox session names, the accepted argument set beyond
  refusing an option-like first argument, the product code, the publication
  evaluator, or the untracked session helper scripts.

## Decisions

### D1 — Native builder sessions refuse an option-like output directory (`noxfile.py`)

- One module-level helper checks `session.posargs` and calls `session.error`
  with the accepted form when the first positional argument starts with `-`.
  `_verify_native_candidate` and `performance` both call it before
  `_build_native_candidate`, so no build starts and no directory is created.
- The existing check on `posargs[1:]` stays in `_verify_native_candidate`; the
  accepted set is unchanged: one output directory and one optional
  `--basetemp=<path>`.
- The same defect class in `performance` is fixed in the same Change because
  the rule requires correcting every instance of its kind, not only the one
  the scan named.

### D2 — Workflow loader owns its resolver mapping (`tests/forge/workflows/fixtures.py`)

- `WorkflowLoader.yaml_implicit_resolvers` is assigned a new dict built from
  `yaml.SafeLoader.yaml_implicit_resolvers` with the bool resolvers removed.
  `yaml.SafeLoader` and later `yaml.safe_load` calls keep boolean parsing.
- Test: after `_load_yaml` reads a workflow, `yaml.safe_load("flag: true")`
  returns `True`.

### D3 — One Git environment without inherited state (`tools/git_environment.py`)

- `isolated_repository_environment(overrides=None)` returns the host
  environment minus every `GIT_*` key, plus `_CONFIG_ISOLATION`, plus optional
  overrides. `immutable_remote_proof_environment()` is that function with
  `_IMMUTABLE_REMOTE_PROOF`, so the two isolation policies share one source.
- `tests/quality/fixtures.py::git` uses `isolated_repository_environment()`.
  `tests/quality/repository/test_imports.py` records the quality fixture as a
  consumer of that function in the same contract that already names the
  isolated-config and immutable-proof consumers.
- Test: with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` set to another
  repository and its index, `git(tmp_repo, "commit", ...)` commits in the
  temporary repository and leaves the named repository and index unchanged.

### D4 — Dead fixture code is removed

- `tests/quality/fixtures.py::load` and its `importlib.util`, `sys` and
  `ModuleType` imports are deleted; no caller exists.
- `tests/release/publication/fixtures.py` drops the `if "items" in forge`
  branch; `tools/release/publication/verification.py::_evaluation_evidence`
  reads only `repository`, `assets`, `ci` and `release`, and the existing
  deep-freeze test still passes.

### D5 — Unacquired hosted job reruns need the owner's agreement (`docs/guides/forge-operations.md`)

- The `## Runners` paragraph keeps the observation (about 15 minutes, the
  annotation, `macos-latest` capacity), the rerun command's effect on
  cancelled jobs and dependents, and the distinction between an unacquired job
  and a verdict. It replaces "repeated on the same condition" with: report the
  unacquired run to the owner and rerun with `gh run rerun <run> --failed`
  only after their agreement.
- The session helper `run-admission.sh` reports an unacquired-only failure and
  exits without rerunning; the owner-agreement rule therefore also holds for
  the helper that `land.sh` and `publish-github-dev.sh` call.
- Basis: the 2026-12-17 retrospective recorded five cancellations and the
  correction that a retry waits for the owner's agreement.

### D6 — Whole-repository review output has one owner (`docs/governance/evidence-policy.md`)

- The `## Storage and retention` table gains one row: whole-repository review
  output lives in ignored `build/evidence/<review>-<yyyymmdd>/`, one directory
  per review; it is a local review record, not current acceptance authority,
  and is removed once its findings are answered.
- Existing examples: `build/evidence/ocr-scan-20261217/` and
  `build/evidence/retrospective-20261217/`.

### D7 — Session helper scripts

- The ignored session helpers `land.sh` and `queue-prove.sh` already skip the
  GitLab dev ticket when `.ethos/release.toml` declares no gitlab peer and are
  executable, so no tracked file changes for them.

## Risks / Trade-offs

- Refusing an option-like first argument changes the failure from a silently
  wrong acceptance run to an immediate session error; any caller that passed
  an option first was already misusing the session.
- Stripping `GIT_*` from fixture Git could affect a test that deliberately set
  one; the quality inventory and orchestration tests exercise the fixture with
  no such variable and are rerun after the change.

## Migration Plan

No state, release or service is migrated. Each edit is independent and
reversible by reverting its file.

## Review outcome

Independent review of `793cf90b..8d35a24` (fresh read-only reviewer on a `/tmp`
checkout) returned no Critical finding, two Important findings and six Minor
findings. All eight are answered in `8d35a24`:

- **Important — the evidence-policy table failed Prettier.** The table was
  re-padded with the repository Prettier configuration; the new row content is
  unchanged.
- **Important — the new Git fixture test relied on host identity detection.**
  Both `git commit` calls pass an explicit fixture `user.name` and
  `user.email`.
- **Minor — the builder error text was not asserted.** The test now checks the
  message names the output directory and `--basetemp=<path>`.
- **Minor — the builder error string was duplicated.** One module constant
  `_NATIVE_BUILDER_ARGUMENTS` supplies both checks.
- **Minor — the `overrides` parameter was unused.** `immutable_remote_proof_environment()`
  now passes `_IMMUTABLE_REMOTE_PROOF` to `isolated_repository_environment()`.
- **Minor — the rerun clause was dropped.** The Forge guide keeps the statement
  that the rerun also reruns cancelled jobs and their dependents and that
  `Admission` is read again.
- **Minor — the new import contract loop repeated negative assertions.** The
  new consumer check asserts only the positive import; the immutable-proof
  environment behavior is covered by the existing publication Git test.
- **Minor — the OpenSpec artifacts disagreed with the diff.** The proposal
  Impact list and the design D3, D5 and D7 text were corrected.

One scope observation stays outside this Change: other Git subprocess callers
of `isolated_config_environment` still inherit `GIT_*`; they are recorded in
the 2026-12-17 plan's follow-up ledger.
