# Proposal

## Why

ETHOS 0.3.0-beta.1 was published on 2026-12-26 at 00:12:51Z as a pre-release, tagged
`v0.3.0-beta.1`, with the release declaration `ethos-0.3.0-beta.1.mise.toml`. The owner's rule R-68 asks every
governed repository to move its pin to each new ETHOS release at once. The release carries the shared rule of
Change `measures-serve-their-outcome` (the design rule on derived measures and protected outcomes). This
repository pins ETHOS 0.2.0.

## What Changes

- Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.2.0 to 0.3.0-beta.1 and regenerate
  `.config/mise/mise.lock` with native `mise lock --upgrade`.
- Apply the paradigm repair (`ethos lane repair-paradigm --apply`) so `openspec/config.yaml` carries the new
  shared design rule on derived measures and protected outcomes.
- Rebind the repository runtime to 0.3.0-beta.1 through `ethos hook install`.
- Refresh the supply at this Change's close: `nox` to 2026.12.24 in `pyproject.toml [quality]`, and the npm
  lock move the reader admits (`tar` 8.2.1, `chardet` 2.2.2); rewrite the reading.
- The `nox` 2026.12.24 upgrade moves `create_tmp` onto `runner.start_dir`; the orchestration test fixture
  gives its mocked runner a real `start_dir`.
- Record the moves under `Unreleased` in `CHANGELOG.md`.

**BREAKING**: none.

Out of scope: any product code or protocol change; the publication and the Lane's retirement, which follow
landing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The toolchain specification names the product and how its version is declared, not the release;
`.openspec.yaml` sets `skip_specs: true`.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `openspec/config.yaml`, `pyproject.toml`, `uv.lock`,
`package-lock.json`, `tests/quality/orchestration/conftest.py`, `docs/evidence/supply-reading.json`,
`CHANGELOG.md`.
