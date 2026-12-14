# Tasks

## 1. The moves

- [x] 1.1 Move `filelock` to 4.5.3 in `pyproject.toml` and refresh uv's lock
      under its age (D1, D4). Done when `uv sync --locked --check` passes and
      the lock names `filelock` 4.5.3 — `251b0335`; the lock names 4.5.3 and
      `mise run bootstrap` synced the env on it.
- [x] 1.2 Move `renovate_image` to
      `ghcr.io/renovatebot/renovate:45.32.1@sha256:6206ab20…8516` (D2). Done
      when the pin carries that digest and `mise run supply` reports no move
      for it — `251b0335`; the read of 2026-12-14T09:17:53Z reports 0 moves due.
      The image was pulled by digest, and `dependencies:check` (config
      validated) and `dependencies:inspect` (extract in 600 ms) both passed on
      it offline.
- [x] 1.3 Regenerate the CI projections if any file derives from the pin. Done
      when `python -m tools.ci.project --write` changes nothing — it changed
      nothing.
- [x] 1.4 Rewrite the reading with `mise run supply:write` (D3). Done when
      `docs/evidence/supply-reading.json` names 4.5.3 and 45.32.1 as admitted —
      48 rows at 2026-12-14T09:14:38Z in `251b0335`.
- [x] 1.5 Record both moves in `## [Unreleased]` of `CHANGELOG.md` — `251b0335`.

## 2. Verify

- [x] 2.1 Run governance, `ruff`, `ruff format --check` and
      `openspec validate --all --strict`, then `mise run quick` — on `8a664820`
      governance exited 0, OpenSpec passed 10 of 10, prose passed 34 files and
      `mise run quick` passed 653 tests; the check's precheck re-ran governance
      and quality on `c9951b52` at rc=0.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it — receipt `review-rev1.txt` covering
      `094e0b420..c9951b52d`; it answered `changes-required` and its four
      findings are answered in `c9951b52`.
- [x] 2.3 Run `mise run check` under one host ticket on the head this record
      closes, then archive and prove the archive head — the check ran on
      `c9951b52`: ticket 38116 queued 18:06:26, admitted 18:11:28, released
      18:18:18, 3169 passed with 5 skipped and 112 deselected in 204.70 s,
      branch coverage 94.15% under a passing policy, `dependencies:check` rc=0.
