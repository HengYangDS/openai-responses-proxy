# Tasks

## 1. The moves

- [x] 1.1 Move `node`, `uv`, `cue` and `vars.renovate_image` (version and digest) in `.config/mise/config.toml`, `required-version` in `.config/mise/uv.toml`, and `githubActions.mise` with `miseVersion` in `.config/ci/graph/toolchains.cue` (D1, D2) — `03d8aeb1`.
- [x] 1.2 Refresh `mise.lock` with `mise lock --upgrade` and regenerate the CI projections with `python -m tools.ci.project --write` (D3). Done when `mise lock --check` passes and `mise install --locked` succeeds — `03d8aeb1`; lock check rc=0 after pruning cue@0.18.0, node@26.15.0 and uv@0.13.15; `mise install --locked` installed 0 tools (12 already installed); the projection regenerated `.github/workflows/verify.yml` and governance re-ran the projection check clean.
- [x] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when `docs/evidence/supply-reading.json` names the six new versions and `mise run supply` reports 0 moves due — `03d8aeb1`; reading 2026-12-26T10:45:47Z: 0 moves, 6 held, 46 rows, current equals admitted for node, uv, cue, mise-action and mise, renovate 45.51.3 with its digest row matching.
- [x] 1.4 Record the moves in `## [Unreleased]` of `CHANGELOG.md` (D5) — `03d8aeb1`.

## 2. Verify

- [x] 2.1 Run governance, `ruff`, `ruff format --check`, `openspec validate --all --strict` and `mise run quick` — on `2e5cea53`: governance rc=0 (38s), quality rc=0, OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed; no Python file changed, so ruff has nothing new to judge.
- [ ] 2.2 Take one independent review of the whole Change and answer its findings (design Review).
