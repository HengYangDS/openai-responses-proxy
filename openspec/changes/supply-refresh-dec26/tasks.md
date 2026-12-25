# Tasks

## 1. The move

- [ ] 1.1 Move `cyclopts` to 5.10.0 in `pyproject.toml` and refresh uv's lock under its age (D1, D2). Done when `uv sync --locked --check` passes and the lock names `cyclopts` 5.10.0.
- [ ] 1.2 Rewrite the reading with `mise run supply:write` (D3). Done when `docs/evidence/supply-reading.json` names 5.10.0 as admitted and `mise run supply` reports no move for it.
- [ ] 1.3 Record the move in `## [Unreleased]` of `CHANGELOG.md` (D4).

## 2. Verify

- [ ] 2.1 Run governance, `ruff`, `ruff format --check` and `openspec validate --all --strict`, then `mise run quick`.
