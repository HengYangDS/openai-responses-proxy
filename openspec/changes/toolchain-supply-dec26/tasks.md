# Tasks

## 1. The moves

- [x] 1.1 Move `node`, `uv`, `cue` and `vars.renovate_image` (version and digest) in `.config/mise/config.toml`, `required-version` in `.config/mise/uv.toml`, and `githubActions.mise` with `miseVersion` in `.config/ci/graph/toolchains.cue` (D1, D2) — `03d8aeb1`; the review found the reading admitted Renovate 45.52.0 while the pin stood at 45.51.3, so the pin and digest moved to 45.52.0; the next reading (11:25:44Z) admitted mise 2026.12.18, so `miseVersion` and `tests/forge/workflows/test_supply.py` moved to 2026.12.18 and the projection was regenerated.
- [x] 1.2 Refresh `mise.lock` with `mise lock --upgrade` and regenerate the CI projections with `python -m tools.ci.project --write` (D3). Done when `mise lock --check` passes and `mise install --locked` succeeds — `03d8aeb1`; lock check rc=0 after pruning cue@0.18.0, node@26.15.0 and uv@0.13.15; `mise install --locked` installed 0 tools (12 already installed); the projection regenerated `.github/workflows/verify.yml` and governance re-ran the projection check clean.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when `docs/evidence/supply-reading.json` names the six new versions and `mise run supply` reports 0 moves due — `03d8aeb1`; reading 2026-12-26T11:25:44Z: 0 moves, 6 held, 46 rows, current equals admitted for all six pins, and the renovate 45.52.0 digest row matches.
- [x] 1.4 Record the moves in `## [Unreleased]` of `CHANGELOG.md` (D5) — `03d8aeb1`.

## 2. Verify

- [x] 2.1 Run `mise run bootstrap`, `uv sync --locked --check --all-groups`, governance, `ruff`, `ruff format --check`, `openspec validate --all --strict` and `mise run quick` — on `2e5cea53`: `mise run bootstrap` rc=0 under uv 0.14.0, governance rc=0 (38s), quality rc=0, OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed; the review's test fix and the Renovate 45.52.0 move were re-verified on the following commit.
- [x] 2.2 Take one independent review of the whole Change and answer its findings (design Review) — one review: 2 Important, 3 Minor, all answered in design Review; the answers landed in `42e587b1`, where governance rc=0, quality rc=0, OpenSpec 10 passed and `mise run quick` 660 passed / 26 deselected / 7 subtests passed.
