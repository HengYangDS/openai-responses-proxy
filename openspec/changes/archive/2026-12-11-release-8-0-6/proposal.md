# Proposal

## Why

105 commits wait on `dev` since 8.0.5 (tag `v8.0.5` at `049efd61`) with no release recording them. The ones that
change the payload are the lifecycle repairs — six files under `src/openai_responses_proxy/lifecycle/` (+190/−24)
and `pyproject.toml` (+2/−2), seven files and +192/−26 in all — covering the transaction's completion, execution and
recovery and the record store, together with the filelock runtime pin that moved from 4.3.3 to 4.4.1 on the way. The rest
change the repository's own behaviour: the supply reader, its hold table and the reading gate; the reproducible
bundle work; the accepted performance budgets; the quick-quality editing loop; the Renovate Node-release reading;
and the move to Python 3.14.11 with uv 0.13.14, which lifted both supply holds. The standing supply policy also asks
a release to refresh the declared supply.

## What Changes

- `VERSION` becomes 8.0.6 and the `Unreleased` entries move under `## [8.0.6] - 2026-12-11`.
- The supply reading at the release head reports three admissible moves — filelock 4.4.1 to 4.4.2, Renovate 45.25.2
  to 45.25.3, and one `uv.lock` entry — and this release takes them. The `uv` row stays held: its pin leads its
  admitted release because the owner moved it ahead of the age in `python-3-14-11`, and the reading says so.
- The predecessor fixture's admission runs locally against the published 8.0.5 asset before the proof, as every
  change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change records a release and refreshes the declared supply; every behaviour it carries is stated by the
Change that made it, and `.openspec.yaml` sets `skip_specs: true`.

## Impact

The payload is 8.0.5's plus the lifecycle repairs and the filelock runtime pin (4.3.3 at 8.0.5, 4.4.2 here), so a
native asset built here differs from 8.0.5's in more than `VERSION`. `requires-python` stays `>=3.14,<3.15` and `.config/ci/python-versions` stays `3.14`.
