# Tasks

## 1. The move

- [x] 1.1 Move `cyclopts` to 5.10.0 in `pyproject.toml` and refresh uv's lock under its age (D1, D2). Done when `uv sync --locked --check` passes and the lock names `cyclopts` 5.10.0 — `b0c990d1`; `uv lock --upgrade` moved it and `uv sync --locked --check --all-groups` passed.
- [x] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names 5.10.0 as admitted and `mise run supply` reports no move for it — `b0c990d1`; reading 2026-12-25T21:46:01Z names 5.10.0 admitted and the read of 21:47:48Z reports 0 moves due.
- [x] 1.3 Record the move in `## [Unreleased]` of `CHANGELOG.md` (D4) — `b0c990d1`.

## 2. Verify

- [x] 2.1 Run governance, `ruff`, `ruff format --check` and `openspec validate --all --strict`, then `mise run quick` — on `b0c990d1`: governance rc=0, ruff check and format passed, OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed.
- [x] 2.2 Take one independent review of the whole Change and answer its findings (design Review) — one review: 2 Important, 3 Minor, all answered in design Review.
