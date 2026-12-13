# Tasks

## 1. Move ETHOS

- [x] 1.1 Install and select 0.2.0-beta.15, write the pin and lock it (D1, D2).
      Done when `.config/mise/config.toml`'s pin line names 0.2.0-beta.15 and
      nothing else changed in it, `mise.lock` changed only in ETHOS's entries
      with checksums equal to the GitHub asset digests, and `ethos status` in
      the lane reports runtime 0.2.0-beta.15. In `9ddab2f6` the pin line moved
      alone and the lock moved only in ETHOS's five platform entries;
      `ethos status` and the hook runtime read 0.2.0-beta.15.
- [x] 1.2 Carry the paradigm's opening paragraph in `AGENTS.md`, if beta.15's
      `repair-paradigm --pin` reports that obligation. Done when a second run
      reports no `report_only` entry; the report under beta.14 already read
      `conforming`, so the tick may say "none reported". None reported: the
      applied repair listed `report_only` empty and edited only the pin.
- [x] 1.3 State the release command without `--tag` in
      `docs/operations/forge-operations.md`, and refuse a `--tag` mention beside
      `ethos land --release` in `tools/release/metadata.py` (D3). Done when the
      document's release step passes no `--tag`, the reader's refusal is covered
      by `tests/quality/repository/test_publication.py`, and that file passes.
      `d3d1e8e9`; the file reports 18 passed, the new case among them.
- [x] 1.4 Confirm that no tracked reader of the three removed fields exists
      (D4). Done when `git grep` over the tracked tree returns no reader, and
      the result is stated in this task. `git grep` finds only the prose at
      `AGENTS.md:9` naming the field path, which beta.15 keeps.

## 2. Supply and record

- [x] 2.1 Re-record the supply reading and apply every move it names, as the
      release age admits them. Done when `mise run supply:write` reports no
      unapplied move, `mise run check`'s supply gate passes on the formatted
      reading, and each move is named in this task. One move was due and is
      applied: `@fission-ai/openspec` 2.3.0 -> 2.4.0; its published advisory
      ranges cover 2.3.0 too. The second write reports no move, and
      `mise run dependencies:check` exits 0 (`30cb6881`).
- [x] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move, the operations document and the check, and every
      release still younger than the age. `30cb6881` names filelock 4.5.3,
      OpenSpec 2.4.1, uv 0.13.15, Renovate 45.31.0 and mise 2026.12.7.

## 3. Verify

- [x] 3.1 Run the repository's governance and specification gates on the final
      planning head. Done when `.venv/bin/python -m tools.quality.governance`,
      `ruff` and `openspec validate --all --strict` each exit 0 and the receipts
      are named here. On `629b63f7`: governance prints `"ok": true`; the lane's
      own `.venv/bin/ruff` 0.17.7 with `--config .config/checks/ruff/ruff.toml`
      prints "All checks passed!" and `format --check` "1357 files already
      formatted"; `node_modules/.bin/openspec` 2.4.0 reports 10 passed, 0
      failed. The same three gates also passed inside that head's check ticket.
- [x] 3.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding is answered
      in code or in `design.md`. The reviewer read `a36cb8dc..a3848302` and
      found two Minor findings, both in D3's guard: the new case put `--tag` on
      the command's first line and so never reached the continuation-line
      branch, and `"--tag" in part` also matched `--tag-anchor`. Both are
      answered in code with tests that fail without the fix (`design.md` D6).
      The points it could not settle — the lock's digests, the document's other
      `--tag` uses, the CHANGELOG's held releases — were closed there too.
- [x] 3.3 Run `mise run check` on the head this record closes, and the ETHOS
      full proof of the archived head, each under its own host ticket. Done
      when the check exits 0 and this task names its head and counts. The
      archived head's proof is the land gate; its attestation goes to the pull
      request and the ledger rather than to a task here, because a task ticked
      after the proof would itself be a head the proof does not cover. On
      `b940bb69` it exited 0 under one host ticket: governance and quality ran
      outside it on the same head before the queue line (25 s and 3 s), then
      3169 passed, 5 skipped, 112 deselected in 185 s and the coverage session
      in 189 s, with `dependencies:check` rc=0 (queued 07:07:47Z, admitted
      15:07:47, released 15:14:09 CST; `check-b940bb69.log`).
