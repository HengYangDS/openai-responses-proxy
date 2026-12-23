# Proposal

## Why

ETHOS 0.2.0-beta.18's `ethos status --json` reports no required gap and 19
report-only paradigm gaps on this repository's accepted head `7b22be10`:

- five test files whose negated assertion names a value held only in history
  (`positive-contract`);
- six decision records whose front matter puts the decision fields before
  `state` and lacks the day of the decision in front matter while the body
  carries a `Date:` line (`document-metadata-keys`, `decision-record-form`);
- a GitHub pipeline with no job that runs ETHOS's full proof
  (`pipeline-proof`);
- a npm release age not declared in the Mise environment where npm reads it
  first (`release-age`).

They block nothing, but each is a real departure from the repository
paradigm that the pin Change recorded as outside its scope. This Change
answers all 19 at their owners.

## What Changes

- `docs/decisions/dr-0001` to `dr-0006`: write each decision record's front
  matter in the paradigm order (`subject`, `role`, `state`, `decision_id`,
  `decision_status`, `date`, `relations`), move the `Date:` day from the body
  to `date:` front matter and drop the body line.
- Five test files: restate each flagged denial as a positive contract or a
  declared refused-input set, following the repository's `REFUSED_*` pattern.
- `.config/ci/peers/github/source.cue`, `admission.cue`, `workflow.cue`: add a
  `repository-proof` job that runs `ethos prove --host --execute --full --json`
  under `mise exec --locked --` and makes it part of the product proof jobs;
  project the changed model into `.github/workflows/verify.yml` with
  `python -m tools.ci.project --write`.
- `.config/mise/config.toml`: declare `npm_config_min_release_age = "1"`
  under `[env]`, filled by `ethos lane repair-paradigm --fill release-age`.
- `CHANGELOG.md`: record the answers under `## [Unreleased]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes decision-record metadata, tests, the CI model and
one Mise environment setting; product behavior is unchanged, so its
`.openspec.yaml` sets `skip_specs`.

## Impact

No product code, command output or release asset changes. The new CI job
runs the existing full proof on every product-proof event and joins the
branch-proof requirement list, so a failed proof blocks Admission like the
other product proof jobs. A local proof is not hosted CI, and neither is a
publication or installation of this product.
