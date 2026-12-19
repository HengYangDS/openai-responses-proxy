# Tasks

## 1. Positive contracts in tests (tests first)

- [x] 1.1 Restate the CLI help and error assertions (`tests/cli/test_interface.py`,
      `tests/cli/test_options.py`) as equalities over the exact option lines, option sets, default
      annotations and error text; each test fails before the restatement and passes after it.
- [x] 1.2 Restate the lifecycle, protocol and relay assertions (`tests/lifecycle/`,
      `tests/protocol/`, `tests/relay/`) as exact field sets, environment key sets, rendered unit,
      diagnostic format, projected body and exact log-event sets.
- [x] 1.3 Restate the quality, orchestration and repository assertions (`tests/quality/`) as exact
      commands, output file sets, module public names, import sets and complete gap sets; delete
      the lines already covered by a positive assertion.
- [x] 1.4 Restate the release and workflow assertions (`tests/release/`, `tests/forge/workflows/`)
      as exact public name sets, exact environment mapping, exact scripts and exact command sets;
      delete the line covered by `source_manifest` equality.
- [x] 1.5 Declare the three boundaries as refused input sets in their fixtures
      (`tests/quality/repository/test_privacy.py`,
      `tests/quality/repository/test_publication.py`, `tests/release/test_metadata.py`) and assert
      over each declared set.

## 2. GitHub-only active surface

- [x] 2.1 Rewrite the active spec requirements in `ci-diagnostics`, `product-interface`,
      `repository-organization`, `evidence-layout` and `runtime-upgrade` to state the declared
      GitHub-only peer; remove GitLab-only scenarios; validate
      `openspec validate positive-contracts --strict`.
- [x] 2.2 Rewrite active GitLab mentions in tests and CI retention evidence (`.config/ci/`) and
      the ty output format; confirm `grep -rniw gitlab tests src openspec/specs .config docs`
      outside archives finds only decision records.
- [x] 2.3 Keep GitLab mentions only in archives, `CHANGELOG.md` and decision records; record the
      dr-0004 and dr-0006 classification in this design.

## 3. Verification and closeout

- [x] 3.1 Run the affected suites, then `mise run quick` and `nox -s governance`; all pass.
- [x] 3.2 Independent review of the whole Change on an isolated copy; answer findings in code or
      design.
- [x] 3.3 Check that the ETHOS positive-contract scan section for this repository is empty or each
      remaining line is a declared boundary named here.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
