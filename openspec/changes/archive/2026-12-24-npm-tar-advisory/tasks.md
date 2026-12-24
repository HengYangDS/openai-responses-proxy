# Tasks

## 1. Apply the override

- [x] 1.1 Override `skills` to 1.12.2 in `package.json` and resolve
      `package-lock.json` with the selected npm, scripts ignored (D1, D2). Done
      when the lock resolves `skills` 1.12.2 and `tar` 8.1.12, no `tar` below
      8.0.2 remains, no other package version changes, and `npm audit --json`
      reports zero vulnerabilities. `68192380`: overrides pins `skills` 1.12.2;
      the lock changed only `skills` and `tar`, and removed five packages
      (`@isaacs/fs-minipass`, `chownr`, `minipass`, `minizlib`, `yallist`);
      `npm audit` reports total 0.
- [x] 1.2 Accept the lock with `mise run bootstrap`: `npm ci --ignore-scripts`
      and `npm audit signatures` pass, and `openspec validate --all --strict`
      and `openspec list` run from the lane's installed tree. Done when each
      exits zero. Bootstrap rc=0; `openspec validate --all --strict` passed 10
      of 10 items; `openspec list` named the change; the installed tree holds
      `skills` 1.12.2 and `tar` 8.1.12.
- [x] 1.3 Record the change under `## [Unreleased]` in `CHANGELOG.md`, and
      state that `mise run supply` reports no move due. Done when governance and
      the prose gate pass. The entry sits under `### Security`; `mise run supply`
      reports 0 moves due, 6 held, 46 rows (2026-12-24T08:54:53Z); governance
      exits 0.
- [x] 1.4 Refresh the supply at this close and rewrite the reading (D4). Done
      when `uv lock --upgrade` and `npm update --package-lock-only` moved
      nothing, `mise run supply:write` wrote a reading after the Change's
      creation, and `mise run supply` reports no move due. Both locks moved
      nothing; the reading of 2026-12-24T11:38:17Z holds 46 rows with 0 moves
      due and 6 held and no row error; the offline supply check and the re-read
      exit zero.

## 2. Verify

- [x] 2.1 Run `openspec validate --all --strict`, governance, `mise run quick`
      and `mise run supply`. Done when each exits zero. OpenSpec 10 passed;
      governance 0; quick 660 passed, 26 deselected, 7 subtests passed; supply
      0 moves due.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in code or in
      `design.md`. Done when every finding is answered. A fresh reviewer read
      `75a9addf..5fc5a930` and found one Important and three Minor: the close
      supply refresh was missing from the plan (answered in 1.4 and D4), Node
      was written 26.15.1 instead of 26.15.0 (context corrected), the changelog
      bullet belongs under `### Security` (moved), and D3 lacked an owner and
      review date (named).
- [x] 2.3 Pass the ETHOS full proof under a host ticket. Done when the proof of
      the lane head passes. The proof of `6d5107d7` passed under one host
      ticket: 10 gates, verdict pass, attestation `cb8fe3dd`.
