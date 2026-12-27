# Tasks

## 1. The moves

- [ ] 1.1 Move `vars.renovate_image` (version and digest) in `.config/mise/config.toml` and `miseVersion` in `.config/ci/graph/toolchains.cue`, regenerate the CI projections with `python -m tools.ci.project --write`, and update the tests that pin them (D1, D2). Done when `mise lock --check` passes and the projection check reports no gap.
- [ ] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names renovate 45.54.6 and jdx/mise 2026.12.19 and current equals admitted for all seven held pins.
- [ ] 1.3 Record the moves in `## [Unreleased]` of `CHANGELOG.md` (D4).

## 2. Verify

- [ ] 2.1 Run governance, `openspec validate --all --strict` and `mise run quick`.
- [ ] 2.2 Take one independent review of the whole Change and answer its findings (design Review).
