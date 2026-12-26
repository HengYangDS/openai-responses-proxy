# Tasks

## 1. The moves

- [ ] 1.1 Move `node`, `uv`, `cue` and `vars.renovate_image` (version and digest) in `.config/mise/config.toml`, `required-version` in `.config/mise/uv.toml`, and `githubActions.mise` with `miseVersion` in `.config/ci/graph/toolchains.cue` (D1, D2).
- [ ] 1.2 Refresh `mise.lock` with `mise lock --upgrade` and regenerate the CI projections with `python -m tools.ci.project --write` (D3). Done when `mise lock --check` and `python -m tools.ci.project --check` pass and `mise install --locked` succeeds.
- [ ] 1.3 Rewrite the reading with `mise run supply:write` (D4). Done when `docs/evidence/supply-reading.json` names the six new versions and `mise run supply` reports 0 moves due.
- [ ] 1.4 Record the moves in `## [Unreleased]` of `CHANGELOG.md` (D5).

## 2. Verify

- [ ] 2.1 Run governance, `ruff`, `ruff format --check`, `openspec validate --all --strict` and `mise run quick`.
- [ ] 2.2 Take one independent review of the whole Change and answer its findings (design Review).
