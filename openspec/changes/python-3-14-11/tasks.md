# Tasks

## 1. The holds

- [x] 1.1 Remove both entries from `.config/checks/supply/policy.toml` `[hold]`, leaving the table and the comment
      above it. Done when the file parses with an empty `[hold]` table and `tests/quality/test_supply.py` passes.
- [x] 1.2 Record in `CHANGELOG.md` `[Unreleased]` why the holds went: the uv image ships 3.14.11 itself, and
      python-build-standalone publishes the `linux-aarch64` build the other reason named. Done when the entry names
      both reasons and both pins.

## 2. The runtime

- [x] 2.1 Move Python to 3.14.11 at `[tools] python` and `#ReleaseRuntime.linuxImage`
      (`python:3.14.11-bookworm@sha256:79db614891363dab29381bf6fd091cad93450a35e6dc2305465e327d7796bb0d`), then
      `mise lock python` and `python -m tools.ci.project --write`. Done when `.config/mise/python-release` reads
      `3.14.11`, `.config/ci/linux-release-image` carries that digest, `python -m tools.ci.project` reports no drift,
      and `mise install --locked` provides 3.14.11.
- [x] 2.2 Move uv to 0.13.14 at `[tools] uv`, `.config/mise/uv.toml` `required-version = "==0.13.14"` and
      `_uvPythonImages."3.14"`
      (`ghcr.io/astral-sh/uv:0.13.14-python3.14-trixie-slim@sha256:edc1cbef5044ece3f59957f8d62341d41057aee9841199f13fc812fcdd1d5bd9`),
      then regenerate the projections. Done when `mise exec -- uv --version` reads 0.13.14 and
      `tests/quality/test_verification.py` passes.
- [x] 2.3 Build and verify a native asset on the moved runtime: `mise run release`. Done when it exits 0 with
      `_assert_release_runtime` accepting 3.14.11 and the asset's own verification passing.

## 3. The close refresh

- [x] 3.1 Move Renovate to 45.25.2 at `[vars] renovate_image`
      (`ghcr.io/renovatebot/renovate:45.25.2@sha256:e2aadc3ae020a057e6c8bffc3a3d464c83275fe0e6382e6ac540e6af91e42fdd`),
      pulling that image first, since `dependencies:check` runs it with `--pull=never`. Done when
      `mise run dependencies:check` accepts `.config/checks/renovate/renovate.json5` under it.
- [x] 3.2 Refresh the lock under the declared age: `mise run fix`. Done when `mise run supply` reports no `uv.lock`
      move and the lock's diff names only the entries it moved.
- [x] 3.3 Rewrite the reading: `mise run supply:write`, then one Prettier pass over
      `docs/evidence/supply-reading.json`, because the writer emits one-space JSON and the formatter owns the
      layout. Done when no row carries `move: true`, every `held` row reads as `supply.py:_row` defines it
      (`admitted` absent or below `newest`, the reader's own waiting state rather than a `[hold]` entry), the
      `uv` row is the one this Change explains (its pin leads `admitted` because the owner moved it ahead of
      the release age), `read_at` falls on the head's own date, and `mise run supply` exits 0.
- [x] 3.4 Make the reading's age check compare instants: `tools/quality/supply.py` reports
      `supply_reading_predates` only when the reading is earlier than the creation's earliest instant (start of
      that local day at UTC+14), and reads an offsetless `read_at` as UTC. Done when
      `tests/quality/test_supply.py` passes 36 tests, and the same file without the fix fails
      `test_a_reading_taken_after_the_change_day_began_holds` and `test_the_repository_reading_holds`.
- [x] 3.5 `mise run check` on the head. Done when it exits 0,
      `tests/quality/test_supply.py::test_the_repository_reading_holds` included.
