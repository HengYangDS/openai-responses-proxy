# Tasks

## 1. The moves

- [x] 1.1 Move `vars.renovate_image` (version and digest) in `.config/mise/config.toml` and `miseVersion` in `.config/ci/graph/toolchains.cue`, regenerate the CI projections with `python -m tools.ci.project --write`, and update the tests that pin them (D1, D2) — `2b8957c9`; `mise lock --check` rc=0, the projection regenerated `.github/workflows/verify.yml` (five `version: 2026.12.19`), and `tests/forge/workflows/test_supply.py` plus the Renovate schema comment were updated.
- [x] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names renovate 45.54.6 and jdx/mise 2026.12.19 and current equals admitted for all seven held pins — `2b8957c9`; reading 2026-12-27T15:52:46Z: 0 moves, 7 held, 46 rows, current equals admitted for all seven held pins, renovate 45.54.6 digest row matches.
- [x] 1.3 Record the moves in `## [Unreleased]` of `CHANGELOG.md` (D4) — `2b8957c9`.

## 2. Verify

- [x] 2.1 Run governance, `openspec validate --all --strict` and `mise run quick` — on `307d686d`: governance rc=0, OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed.
- [x] 2.2 Take one independent review of the whole Change and answer its findings (design Review) — one review: 0 Important, 3 Minor, all answered in design Review.
