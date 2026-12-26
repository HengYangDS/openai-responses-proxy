# Tasks

## 1. The move

- [ ] 1.1 Move `vars.renovate_image` (version and digest) in `.config/mise/config.toml` to 45.53.0 (D1, D2).
- [ ] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names renovate 45.53.0 and the supply report shows current equal to admitted for all six held pins.
- [ ] 1.3 Record the move in `## [Unreleased]` of `CHANGELOG.md` (D4).

## 2. Verify

- [ ] 2.1 Run governance, `openspec validate --all --strict` and `mise run quick`.
- [ ] 2.2 Take one independent review of the whole Change and answer its findings (design Review).
