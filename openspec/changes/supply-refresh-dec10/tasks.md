# Tasks

## 1. The reader and its check

- [x] 1.1 Add `tools/quality/supply.py`: it reads every declared pin from its own file, resolves each published
      release and image digest, derives the age from Mise's declaration plus Renovate's buffer, and reports, writes or
      checks. Done when the lane's report matches the ignored reader's 2026-12-10T07:09:06Z reading row for row.
      — `build/runtime/work/supply-report.log` names the same five moves: filelock 4.3.3 → 4.4.1, Python
      3.14.10 → 3.14.11 at `[tools]` and at the release image, Renovate 45.20.7 → 45.24.4, and uv's lock.
- [x] 1.2 Add the `supply` and `supply:write` Mise tasks beside the dependency ones. Done when both run from the lane
      root and the write lands at `docs/evidence/supply-reading.json`. — both tasks ran from the lane root; the
      write landed there at 2026-12-10T09:51:29Z (`build/runtime/work/supply-write.log`). The design's first choice,
      `.config/checks/supply/reading.json`, is refused by ETHOS as a configuration carrier (D1).
- [x] 1.3 Add `tests/quality/test_supply.py`: the offline check's four refusals, and the declaration parsing the
      rows rest on. Done when the check fails while no reading exists, passes after `supply:write`, and the file's
      other tests pass. — 8 tests pass, including the missing-reading refusal and the repository reading's own
      gate; `mise run quick` runs them (592 passed).
- [x] 1.4 Amend `release-governance`'s `Dependency updates follow release age and kind` with the recorded reading and
      the check's scenario. Done when `openspec validate --all --strict` passes and the prose gate exits 0.

## 2. The moves

- [x] 2.1 Move Python to 3.14.11 in `[tools]`, `mise.lock`, the release image digest and the Changelog. Done when
      `mise install --locked` provides 3.14.11 and the Nox release session accepts the asset on it. — the pin, the
      lock, the image digest and the Changelog carry 3.14.11; `mise install --locked` provided it
      (`build/runtime/work/mise-install.log`), and `nox -s release_asset` accepted the asset on it at
      `fa115865`: 53 tests in 191.99 s, the macos-arm64 archive `f5d1a99b…` with its manifest and `SHA256SUMS`
      (ticket `01796899287443204000-…`, admitted 2026-12-10T10:42:07Z).
- [x] 2.2 Move filelock to 4.4.1 and refresh uv's and npm's locks under the age. Done when `uv lock --check` passes
      and the lock diffs show the move and nothing lower than a previously admitted version. — uv's lock moved
      platformdirs 4.14.10, python-discovery 1.9.11 and virtualenv 21.17.0 alongside, npm's lock did not move, and
      the reading's own lock rows are empty (`mise run supply`: 0 moves).
- [x] 2.3 Move Renovate to 45.24.2 with the digest the registry reports for the tag. Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass offline on the new pin. — the pin
      landed at the line's newest, 45.24.5, at digest `sha256:7b3a6f51…3527`; both tasks pass on it (read
      2026-12-10T10:00:26Z).

## 3. The reading

- [x] 3.1 Write the reading after the moves. Done when `mise run supply:write` leaves no row with a due move and
      `mise run supply` exits 0. — 48 rows, 0 due, 4 held, read 2026-12-10T09:51:29Z.
- [x] 3.2 Record the reading's summary and its age lines in the design. Done when every moved pin's line and the
      reading's time are named there. — the design's Readings table carries all three reads and the four held rows.
