# Tasks

## 1. Answer the reported gaps

- [ ] 1.1 Write the six decision records' front matter in the paradigm order and
      move each record's day to `date:` (D1). Done when the paradigm reports
      neither `document-metadata-keys` nor `decision-record-form` for
      `docs/decisions/dr-0001` to `dr-0006`.
- [ ] 1.2 Restate the five flagged test assertions as positive contracts or
      declared refused-input sets (D2). Done when those five test files pass
      and the paradigm reports no `positive-contract` gap.
- [ ] 1.3 Add a `repository-proof` GitHub job that runs ETHOS's full proof to
      the CI model, regenerate the workflow and follow the model in the CI
      tests (D3). Done when `.github/workflows/verify.yml` has the job with its
      run step, `python -m tools.ci.project` reports no drift, the CI tests
      pass, and the paradigm reports no `pipeline-proof` gap.
- [ ] 1.4 Fill npm's release age in the Mise environment (D4). Done when
      `.config/mise/config.toml` holds `npm_config_min_release_age = "1"`
      under `[env]`, the release-age tests pass, and the paradigm reports no
      `release-age` gap.
- [ ] 1.5 Record the answers in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry names the decision-record, test, CI proof job and npm
      release-age changes.

## 2. Verify

- [ ] 2.1 Run the gates on the final planning head. Done when governance,
      ruff, `openspec validate --all --strict`, the CI projection check and
      the targeted tests exit 0, and `ethos lane repair-paradigm --json`
      reports no report-only gap.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      and answer every finding in code or in `design.md`. Done when each
      finding is answered.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
