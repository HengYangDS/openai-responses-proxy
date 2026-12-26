# Tasks

## 1. Pin and shared rule

- [ ] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to 0.3.0-beta.1 and regenerate `.config/mise/mise.lock` with native `mise lock` (D1). Done when the lock holds 0.3.0-beta.1 with the checksum equal to the release's `SHA256SUMS` and `mise lock --check --json` reports no problem.
- [ ] 1.2 Apply `ethos lane repair-paradigm --apply` so `openspec/config.yaml` carries the new shared design rule (D2). Done when the paradigm report has no required gap.
- [ ] 1.3 Rebind the repository runtime to 0.3.0-beta.1 with `ethos hook install` (D3). Done when `ethos status --json` reports 0.3.0-beta.1 with no required gap.
- [ ] 1.4 Take the close supply refresh: `nox` to 2026.12.24 and the npm lock move the reader admits (D4). Done when `mise run supply:write` records a reading with 0 moves due.
- [ ] 1.5 Record the moves under `Unreleased` in `CHANGELOG.md`.

## 2. Verify

- [ ] 2.1 Run governance, `ruff`, `ruff format --check` and `openspec validate --all --strict`, then `mise run quick`.
- [ ] 2.2 Take one independent review of the whole Change and answer its findings (design Review).
