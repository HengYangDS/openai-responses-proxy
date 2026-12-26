# Tasks

## 1. Pin and shared rule

- [x] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to 0.3.0-beta.1 and regenerate `.config/mise/mise.lock` with native `mise lock` (D1). Done when the lock holds 0.3.0-beta.1 with the checksum equal to the release's `SHA256SUMS` and `mise lock --check --json` reports no problem — `1022c5ea`; the pin was moved by edit and `ethos lane repair-paradigm --pin --apply` reports conforming; `mise lock --upgrade` wrote lockfile version 5 and pruned 0.2.0, the macos-arm64 checksum `9ac841d7…` equals the release's `SHA256SUMS`, `mise lock --check --json` reports 0 problems over 55 entries, `mise install --locked` reports all tools installed.
- [x] 1.2 Apply `ethos lane repair-paradigm --apply` so `openspec/config.yaml` carries the new shared design rule (D2). Done when the paradigm report has no required gap — `1022c5ea`; the apply reported `repaired` and `ethos status` reads pass.
- [x] 1.3 Rebind the repository runtime to 0.3.0-beta.1 with `ethos hook install` (D3). Done when `ethos status --json` reports 0.3.0-beta.1 with no required gap — `1022c5ea`; `ethos hook install --runtime <absolute 0.3.0-beta.1 runtime path> --reason …` reported `installed` with digest `afc4dcbf…`, and `ethos --version` reads 0.3.0-beta.1.
- [x] 1.4 Take the close supply refresh: `nox` to 2026.12.24 and the npm lock move the reader admits (D4). Done when `mise run supply:write` records a reading with 0 moves due — `1022c5ea` and `81b9b61a`; `nox` 2026.12.24, `tar` 8.2.1, `chardet` 2.2.2; reading 2026-12-26T05:55:03Z reports 0 moves due and 6 held; the nox upgrade needed `runner.start_dir` in the orchestration test fixture.
- [x] 1.5 Record the moves under `Unreleased` in `CHANGELOG.md` — `1022c5ea`.

## 2. Verify

- [x] 2.1 Run governance, `ruff`, `ruff format --check` and `openspec validate --all --strict`, then `mise run quick` — on `81b9b61a`: governance rc=0, quality (ruff check and format, ty) passed, OpenSpec 10 passed, `mise run quick` 660 passed / 26 deselected / 7 subtests passed.
- [x] 2.2 Take one independent review of the whole Change and answer its findings (design Review) — one review: 2 Important, 6 Minor, all answered in design Review.
