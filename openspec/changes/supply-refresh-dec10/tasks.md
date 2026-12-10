# Tasks

## 1. The reader and its check

- [ ] 1.1 Add `tools/quality/supply.py`: it reads every declared pin from its own file, resolves each published
      release and image digest, derives the age from Mise's declaration plus Renovate's buffer, and reports, writes or
      checks. Done when the lane's report matches the ignored reader's 2026-12-10T07:09:06Z reading row for row.
- [ ] 1.2 Add the `supply` and `supply:write` Mise tasks beside the dependency ones. Done when both run from the lane
      root and the write lands at `.config/checks/supply/reading.json`.
- [ ] 1.3 Add `tests/quality/test_supply.py`: the offline check's four refusals, and the declaration parsing the
      rows rest on. Done when the check fails while no reading exists, passes after `supply:write`, and the file's
      other tests pass.
- [ ] 1.4 Amend `release-governance`'s `Dependency updates follow release age and kind` with the recorded reading and
      the check's scenario. Done when `openspec validate --all --strict` passes and the prose gate exits 0.

## 2. The moves

- [ ] 2.1 Move Python to 3.14.11 in `[tools]`, `mise.lock`, the release image digest and the Changelog. Done when
      `mise install --locked` provides 3.14.11 and the nox release session accepts the asset on it.
- [ ] 2.2 Move filelock to 4.4.1 and refresh uv's and npm's locks under the age. Done when `uv lock --check` passes
      and the lock diffs show the move and nothing lower than a previously admitted version.
- [ ] 2.3 Move Renovate to 45.24.2 with the digest the registry reports for the tag. Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass offline on the new pin.

## 3. The reading

- [ ] 3.1 Write the reading after the moves. Done when `mise run supply --write` leaves no row with a due move and
      `mise run supply` exits 0.
- [ ] 3.2 Record the reading's summary and its age lines in the design. Done when every moved pin's line and the
      reading's time are named there.
