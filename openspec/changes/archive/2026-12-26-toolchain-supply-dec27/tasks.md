# Tasks

## 1. The move

- [x] 1.1 Move `vars.renovate_image` (version and digest) in `.config/mise/config.toml` to 45.53.0 (D1, D2) — `8a4e5ac3`.
- [x] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names renovate 45.53.0 and current equals admitted for all six held pins — `8a4e5ac3`; reading 2026-12-26T23:31:25Z: 0 moves, 6 held, 46 rows, current equals admitted for all six, renovate 45.53.0 digest row matches.
- [x] 1.3 Record the move in `## [Unreleased]` of `CHANGELOG.md` (D4) — `8a4e5ac3`.

## 2. Verify

- [x] 2.1 Run governance, `openspec validate --all --strict` and `mise run quick` — on `54333bef9e279ac43202d409778d00f4620f864e`: governance rc=0 (38s), OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed.
- [x] 2.2 Take one independent review of the whole Change and answer its findings (design Review) — one review: 0 Important, 4 Minor, all answered in design Review.
