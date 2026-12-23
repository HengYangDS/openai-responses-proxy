# Design

## Context

| Fact               | Value                                                                                                  | Read                                                        |
| ------------------ | ------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------- |
| Accepted head      | `7b22be10`                                                                                             | `git rev-parse dev`, 2026-12-23                             |
| ETHOS runtime      | `0.2.0-beta.18`                                                                                        | `ethos status --json` in the lane, 2026-12-23               |
| Status verdict     | `pass`, required gaps empty, 19 report-only gaps                                                       | `ethos status --json`, 2026-12-23                           |
| Report breakdown   | 5 positive-contract, 6 document-metadata-keys, 6 decision-record-form, 1 pipeline-proof, 1 release-age | same read                                                   |
| Repair suggestions | all 19 with their repair text                                                                          | `ethos lane repair-paradigm --json` in the lane, 2026-12-23 |

## Goals / Non-Goals

**Goals:** Answer all 19 report-only gaps at their owners so that
`ethos lane repair-paradigm --json` reports no report-only gap and
`ethos status --json` reports no paradigm gap on the lane head, without
changing product behavior.

**Non-Goals:** No change to product code, CLI output, the ETHOS pin, the
declared release age or the protocol. No change to the release-age tool's
npmrc carrier (see D4).

## Decisions

**D1 — Decision records take the paradigm's front-matter grammar.** Each of
`docs/decisions/dr-0001` to `dr-0006` writes front matter in the order
`subject`, `role`, `state`, `decision_id`, `decision_status`, `date`,
`relations`; the day currently written as `- Date: YYYY-MM-DD` in the body
moves to `date:` and the body line is removed. The values are the records'
own existing days. `- Last amended:` lines are not a `status`/`date` body
label under the rule and stay. Done when the paradigm reports neither
`document-metadata-keys` nor `decision-record-form` for these files.

**D2 — The five denials become positive contracts or refused-input sets.**
Following the repository's existing `REFUSED_*` pattern
(`tests/quality/repository/test_privacy.py`,
`test_publication.py`, `tests/release/test_metadata.py`), each flagged
assertion is restated as an equality over a declared set:

- `tests/forge/test_dependency_proposals.py`: a `REFUSED_PROPOSAL_OWNERS`
  tuple names `renovate` and `dependabot`; the package and workflow texts
  assert the owners found in them equal `[]`.
- `tests/lifecycle/supervision/test_services.py`:
  `REFUSED_PRODUCT_CONFIGURATION = ("OPENAI_RESPONSES_PROXY_",)`; each
  rendered definition asserts the names found equal `[]`.
- `tests/quality/repository/test_product_boundaries.py`: the `serving`
  package's Python files equal the complete accepted list by equality; the
  existing positive file checks stay.
- `tests/relay/test_input_recovery.py`: the accepted test asserts the
  complete sorted set of `event=` names in the captured logs equals the
  eight names the test produces (including the accepted variant recovery
  and `response_failed_compact_recovery`), the same form the neighbouring
  test already uses.
- `tests/relay/test_routes.py`: each rejection test declares the private
  request text in a refused-echo tuple and asserts the items found in the
  response equal `[]`.

Done when the paradigm reports no `positive-contract` gap and the five
files' tests pass.

**D3 — The GitHub pipeline gains a job that runs ETHOS's full proof.** The
CUE model under `.config/ci/` is the repository's one pipeline source, and
`python -m tools.ci.project --write` projects it. A `repository-proof` job
in `peers/github/source.cue` runs on every product-proof event
(`#Conditions.productProof`) with the quality and ETHOS tools enabled,
installs locked Node and Python dependencies as `source-and-governance`
does, and runs `ethos prove --host --execute --full --json` under the
`mise exec --locked --` prefix as its plain run step. It is added to
`#ProductProofJobs` in
`admission.cue` and the `workflow.cue` job map, so it joins the
branch-proof needs and admission rules. The projection is regenerated, and
`tests/ci/test_admission.py`'s product-proof list follows the model. Done
when the projected `.github/workflows/verify.yml` holds that job and run
step, `python -m tools.ci.project` reports no drift, the CI tests pass, and
the paradigm reports no `pipeline-proof` gap.

**D4 — Both npm carriers are filled from the one declaration.** Under Mise
npm reads `npm_config_min_release_age` before every npm configuration file,
and the paradigm compares that value in whole days. The library
`tools.quality.release_age` reads, fills and checks both npm carriers from
the declared `minimum_release_age = "24h"`: the `npm_config_min_release_age`
line under `[env]` in `.config/mise/config.toml`, and `min-release-age` in
`.config/npm/npmrc` for npm run outside Mise. The ETHOS fill repair wrote
the Mise line once; `mise run fix` and `mise run check` maintain both from
then on, and an age of zero removes both npm lines. Done when the paradigm
reports no `release-age` gap and `tests/quality/test_release_age.py`
passes.

**D5 — One Change answers all 19 gaps.** They are all report-only
departures from the same beta.18 paradigm reading of the accepted head, and
each fix is small at its owner; answering them together lets one proof and
one landing close the whole reported set. The archived Change
`ethos-beta-18-pin` already recorded the 19 items, so this Change names them
by the paradigm's own obligation names and does not restate its Context.

## Risks / Trade-offs

- **The proof job adds CI time and can fail on a platform gap.** It runs
  the same full proof the lane proof runs locally; existing product-proof
  jobs already run the same Python gates. If the hosted runner lacks a tool
  or time, the fix is in the job model, not a skipped check.
- **Adding the job to `#ProductProofJobs` makes it gate Admission.** That
  is intended: a full proof failure is a branch-proof failure like the
  other product jobs. The list is in one model place and tests follow it.
- **Changing decision-record front matter touches six historical records.**
  Only metadata order and the day's home change; no decision text changes.
