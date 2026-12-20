# Proposal

## Why

Seven engineering-system spots let a builder session accept a test option as its
output directory, let a test fixture change process-wide state, or leave the
recorded operating rules behind the practice (plan 2026-12-17, P7; root causes
W5, W6 and E6/E7):

- `noxfile.py::_verify_native_candidate` validates only the arguments after the
  first positional one and `performance` reads `posargs[0]` unvalidated, so a
  first argument such as `--collect-only` becomes the resolved output directory
  and the acceptance run silently proceeds without it.
- `tests/forge/workflows/fixtures.py::_load_yaml` filters the bool resolver of
  `WorkflowLoader`, which shares `yaml.SafeLoader.yaml_implicit_resolvers`, so
  every later `yaml.safe_load` in the process stops parsing booleans.
- `tests/quality/fixtures.py::git` inherits `GIT_DIR`, `GIT_WORK_TREE` and
  `GIT_INDEX_FILE`, so a host environment pointing at another repository can
  redirect fixture commits away from the temporary repository.
- `tests/quality/fixtures.py::load` has no caller and drags in `importlib.util`,
  `sys` and `ModuleType`.
- `tests/release/publication/fixtures.py` carries a branch that copies `items`
  into the hosted projection, which the publication evaluator never reads.
- `docs/guides/forge-operations.md` repeats an unacquired hosted job rerun on
  the same condition without the owner's agreement that the 2026-12-17
  retrospective recorded.
- Whole-repository review output (`build/evidence/<review>-<yyyymmdd>/`) has no
  owner row in the evidence policy.

## What Changes

- Native builder sessions refuse a first positional argument that begins with
  `-` before building the native candidate, and name the accepted form.
- The workflow YAML loader installs its own resolver mapping instead of
  mutating the shared one.
- `tools/git_environment.py` gains one function that returns the host
  environment without inherited `GIT_*` state or personal configuration;
  `immutable_remote_proof_environment` and the quality fixture `git` use it.
- The dead `load` helper and the no-op publication fixture branch are removed.
- The Forge guide requires the owner's agreement before rerunning a run whose
  failed or cancelled jobs were all unacquired by a hosted runner.
- The evidence policy names ignored `build/evidence/<review>-<yyyymmdd>/` as
  the owner of whole-repository review output, one directory per review, as a
  local record and not current acceptance authority.

Not breaking: no product behavior, CLI surface, wire protocol or release asset
changes; no dependency is added. The session helper scripts under the ignored
`build/runtime/work/` tree already follow the one-peer policy and the
executable bit (verified 2026-12-19 and again in this Change's design); no
tracked file changes for them. The plan's optional `CONTRIBUTING` review
cadence note is not added because the owner did not ask for a repeated review
pass; the repository rule of one independent review per code Change already
stands.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ci-diagnostics`: native builder sessions refuse an option-like first
  positional argument before building; quality fixture Git ignores inherited
  `GIT_*` state; the workflow YAML loader keeps its resolver override to its
  own loader.
- `release-governance`: an unacquired hosted job is an infrastructure fact, and
  its rerun waits for the owner's agreement.
- `evidence-layout`: whole-repository review output lives under ignored
  `build/evidence/<review>-<yyyymmdd>/` with one directory per review and is
  not current acceptance authority.

## Impact

- `noxfile.py`
- `tools/git_environment.py`
- `tests/quality/fixtures.py`
- `tests/quality/repository/test_imports.py`
- `tests/forge/workflows/fixtures.py`
- `tests/release/publication/fixtures.py`
- `docs/guides/forge-operations.md`
- `docs/governance/evidence-policy.md`
- Tests: `tests/quality/orchestration/test_native_builder_arguments.py`,
  `tests/quality/repository/test_git_fixtures.py`,
  `tests/forge/workflows/test_fixtures.py`,
  `tests/quality/repository/test_imports.py`.
- Acceptance: the focused suites, then `mise run quick`, then the Change's full
  proof and hosted CI. This Change states no release, installation or
  runtime-acceptance claim.
