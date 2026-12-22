# Tasks

## 1. Move ETHOS

- [x] 1.1 Install 0.2.0-beta.18, write the pin and lock it (D1, D2).
      Done when `.config/mise/config.toml`'s pin line names 0.2.0-beta.18 and
      nothing else changed in it, `mise.lock` changed only in ETHOS's entries
      with checksums equal to the GitHub asset digests, and `ethos status` in
      the lane reports runtime 0.2.0-beta.18. The pin line moved alone;
      `mise.lock` changed only in ETHOS's five platform entries, each checksum
      equal to the GitHub asset digest; `ethos status` reports 0.2.0-beta.18.
- [x] 1.2 Declare the screen module in `.ethos/profile.toml` (D3).
      Done when `ethos status --json` under beta.18 reports no screen or
      structured-logging gap and no unused `[screen].modules` entry. The
      declared module is `src/openai_responses_proxy/cli/presentation.py`;
      the report names no screen gap and no unused entry.
- [x] 1.3 Confirm that no other beta.18 obligation reaches the tree (D4).
      Done when `ethos status --json` reports no required gap, and the result
      is stated in this task. `required_gaps` is empty; `reported_gaps` holds
      19 report-only gaps (5 positive-contract, 6 document-metadata-keys, 6
      decision-record-form, 1 pipeline-proof, 1 release-age), none a screen gap
      and none blocking.

## 2. Record

- [x] 2.1 Re-record the supply reading and apply every move it names, as the
      release age admits them. Done when `mise run supply:write` reports no
      unapplied move and each move is named in this task. The reading of
      2026-12-22T15:40:31Z records 46 rows and names no move; its `held`
      count is 8: six policy-held toolchain pins (node 26.15.1, uv 0.14.0,
      cue 0.18.1, Renovate 45.46.0, mise-action 5.6.2, mise 2026.12.14),
      `@fission-ai/openspec` 2.4.2 still younger than the age, and
      `HengYangDS/ethos`, which publishes no stable release.
- [x] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move, the screen declaration, and the owner's waiver of the
      release age for this pin. `06ac159c` adds the entry and the reading.

## 3. Verify

- [x] 3.1 Run the repository's governance and specification gates on the final
      planning head. Done when `.venv/bin/python -m tools.quality.governance`,
      `ruff` and `openspec validate --all --strict` each exit 0 and the receipts
      are named here. On `9a0f933d` (after the review answers): governance
      exits 0 with `"ok": true`; ruff 0.17.8 reports all checks passed and 366
      files already formatted; OpenSpec reports 10 passed, 0 failed.
- [x] 3.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding is answered
      in code or in `design.md`. The reviewer read `6921b7ee..a28e8ad9` and found
      1 Important (task 3.1 named ruff 0.17.7; the pinned version is 0.17.8)
      and 7 Minor (stale context rows, a placeholder read time, an incomplete
      task sentence, the `held` count, an overstated screen-writer claim and
      CHANGELOG wording); all are answered in `9a0f933d`.
- [ ] 3.3 Run `mise run check` on the head this record closes, and the ETHOS
      full proof of the archived head, each under its own host ticket. Done
      when the check exits 0 and this task names its head and counts.
