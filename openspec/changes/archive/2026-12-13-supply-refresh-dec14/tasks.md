# Tasks

## 1. The moves

- [x] 1.1 Move `filelock` and refresh uv's lock under its age (D3). Done when
      `pyproject.toml` names the newest admitted `filelock`, `uv lock --check`
      passes, and the lock diff shows only the moves the reading names.
      `filelock==4.5.2` in `aec7f82f`; `uv lock --check` resolves 48 packages;
      the lock moves `filelock`, `python-discovery` 1.9.12 and `virtualenv`
      21.17.5 only.
- [x] 1.2 Move `@fission-ai/openspec` to 2.4.1 in `package.json` and its lock.
      Done when `npm exec --offline -- openspec --version` reads 2.4.1 and the
      lock diff moves only that package and `skills` 1.9.1, which it requires
      exactly. It reads 2.4.1, and the lock diff moves exactly those two.
- [x] 1.3 Move Renovate to 45.30.9 at its index digest (D4). Done when
      `mise run dependencies:check` and `mise run dependencies:inspect` pass
      offline on the new pin. Both exit 0 on `sha256:c629fe4d…`, and
      `dependencies:check` again after the check of `71edb481`.
- [x] 1.4 Move the Mise image, `miseVersion` and `min_version` to 2026.12.7 (D1,
      D2) and regenerate both CI projections. Done when the CUE source, both
      projections and `min_version` read 2026.12.7 and `tools.ci.project` reports
      no stale projection. All read 2026.12.7 (`sha256:84fba520…`), and the
      reconcile without `--write` exits 0.

## 2. The reading and the record

- [x] 2.1 Write the reading after the moves. Done when `mise run supply:write`
      leaves no due move and `mise run supply` exits 0. Written
      2026-12-13T22:20:09Z: 48 rows, 0 due, 4 held.
- [x] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names each move, the runner upgrade that admits Mise, and every release
      still younger than the age. Two entries in `71edb481`: the runtime move,
      and the supply refresh with the held `cyclopts` 5.7.6, `filelock` 4.5.3
      and Renovate 45.32.3.

## 3. Verify

- [x] 3.1 Run governance, `ruff` and `openspec validate --all --strict` on the
      final planning head. Done when each exits 0 and the receipts are named here.
      On `71edb481`: governance prints `"ok": true`; `ruff check` prints "All
      checks passed!" and `format --check` "1366 files already formatted";
      OpenSpec 2.4.1 reports 10 passed, 0 failed.
- [x] 3.2 Read one independent review of the whole Change by a fresh session that
      has not seen it, and answer it. Done when every finding is answered in code
      or in `design.md`. The review of `a9fadc1f..aec7f82f` found no Critical,
      one Important, three Minor and three Nit; all are answered in
      `71edb481` and listed in `design.md` under Review.
- [x] 3.3 Run `mise run check` under one host ticket on the head this record
      closes. Done when it exits 0 and this task names its head and counts. On
      `71edb481` its parts ran as three commands and each exited 0: the
      environment check, governance and quality outside the ticket (45 s); then,
      in one host ticket, `nox -s tests coverage` with 3169 passed, 5 skipped,
      112 deselected in 203.66 s and the coverage session (queued 22:50:47Z,
      admitted 22:55:33Z, released 23:02:32Z); then `dependencies:check`. Logs
      `precheck-`, `check-` and `dependencies-71edb481.log` under the lane's
      ignored `build/ethos/proxy-358ac825/`, preserved to the root's
      `build/ethos/` at retirement.
- [x] 3.4 Read the supply again immediately before the archive (D3). Done when
      `mise run supply` exits 0 on the head that 3.3 covers; a move it names
      lands first, 3.1 and 3.3 run again on the new head, and a runtime
      dependency's move goes back through 3.2. At 2026-12-13T23:03:49Z on
      `71edb481`: 48 rows, 0 due, 4 held; exit 0.
