# Tasks

## 1. Answer the reported gaps

- [x] 1.1 Write the six decision records' front matter in the paradigm order and
      move each record's day to `date:` (D1). Done when the paradigm reports
      neither `document-metadata-keys` nor `decision-record-form` for
      `docs/decisions/dr-0001` to `dr-0006`.
- [x] 1.2 Restate the five flagged test assertions as positive contracts or
      declared refused-input sets (D2). Done when those five test files pass
      and the paradigm reports no `positive-contract` gap. The five files'
      tests passed (38 passed, 11 subtests passed on the first run; 149 passed
      with the affected areas after the routes restatement) and the report
      names no `positive-contract` gap.
- [x] 1.3 Add a `repository-proof` GitHub job that runs ETHOS's full proof to
      the CI model, regenerate the workflow and follow the model in the CI
      tests (D3). Done when `.github/workflows/verify.yml` has the job with its
      run step, `python -m tools.ci.project` reports no drift, the CI tests
      pass, and the paradigm reports no `pipeline-proof` gap. `2217ab0` adds
      the job; `python -m tools.ci.project` exits 0, the CI tests pass (51
      passed), and the report names no `pipeline-proof` gap. `580ed66` gives
      the job its installed-set cache key, its ETHOS prerequisites step, a
      60-minute timeout and its retained-shell record; `test_supply.py`,
      `test_ethos_prerequisites.py` and the CI tests pass.
- [x] 1.4 Fill npm's release age in the Mise environment (D4). Done when
      `.config/mise/config.toml` holds `npm_config_min_release_age = "1"`
      under `[env]`, the release-age tests pass, and the paradigm reports no
      `release-age` gap. The fill repair added the line; `tests/quality/test_release_age.py` and
      `tests/quality/test_npm_supply.py` pass, and the report names no
      `release-age` gap. `580ed66` makes `tools.quality.release_age` fill and
      check the Mise environment line too; the release-age tests pass.
- [x] 1.5 Record the answers in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry names the decision-record, test, CI proof job and npm
      release-age changes. `2217ab0` adds the entry.

## 2. Verify

- [x] 2.1 Run the gates on the final planning head. Done when governance,
      ruff, `openspec validate --all --strict`, the CI projection check and
      the targeted tests exit 0, and `ethos lane repair-paradigm --json`
      reports no report-only gap. On `580ed66`: governance exits 0; ruff check
      and format pass (1469 files already formatted); `openspec validate --all
    --strict` reports 10 passed; the projection check exits 0; the targeted
      tests report 212 passed, 28 subtests passed; the paradigm preview reports
      conforming with report_only empty.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      and answer every finding in code or in `design.md`. Done when each
      finding is answered. The fresh reviewer read `7b22be10..59a8b36d` and
      found 2 Important (the repository-proof job broke
      `test_only_commit_admission_installs_ethos`, and npm's release age had a
      second carrier not filled by `tools.quality.release_age`) and 2 Minor
      (the proof job's 30-minute timeout was shorter than its gates and it
      lacked the ETHOS prerequisites step). All four are answered in
      `580ed66`: the allowed ETHOS jobs and install selection follow the
      model, the release-age library fills and checks both npm carriers, the
      timeout is 60 minutes and the prerequisites step is added and retained.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
