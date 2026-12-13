# Tasks

## 1. The moves

- [ ] 1.1 Move `filelock` and refresh uv's lock under its age (D3). Done when
      `pyproject.toml` names the newest admitted `filelock`, `uv lock --check`
      passes, and the lock diff shows only the moves the reading names.
- [ ] 1.2 Move `@fission-ai/openspec` to 2.4.1 in `package.json` and its lock.
      Done when `npm exec --offline -- openspec --version` reads 2.4.1 and the
      lock diff moves only that package and `skills` 1.9.1, which it requires
      exactly.
- [ ] 1.3 Move Renovate to 45.30.9 at its index digest (D4). Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass
      offline on the new pin.
- [ ] 1.4 Move the Mise image, `miseVersion` and `min_version` to 2026.12.7 (D1,
      D2) and regenerate both CI projections. Done when the CUE source, both
      projections and `min_version` read 2026.12.7 and `tools.ci.project` reports
      no stale projection.

## 2. The reading and the record

- [ ] 2.1 Write the reading after the moves. Done when `mise run supply:write`
      leaves no due move and `mise run supply` exits 0.
- [ ] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names each move, the runner upgrade that admits Mise, and every release
      still younger than the age.

## 3. Verify

- [ ] 3.1 Run governance, `ruff` and `openspec validate --all --strict` on the
      final planning head. Done when each exits 0 and the receipts are named here.
- [ ] 3.2 Read one independent review of the whole Change by a fresh session that
      has not seen it, and answer it. Done when every finding is answered in code
      or in `design.md`.
- [ ] 3.3 Run `mise run check` under one host ticket on the head this record
      closes. Done when it exits 0 and this task names its head and counts.
- [ ] 3.4 Read the supply again immediately before the archive (D3). Done when
      `mise run supply` exits 0 on the head that 3.3 covers; a move it names
      lands first, 3.1 and 3.3 run again on the new head, and a runtime
      dependency's move goes back through 3.2.
