# Proposal

## Why

7 commits wait on `dev` since 8.0.6 (tag `v8.0.6` at `cd736e2e`), 21 files and +794/−69. Five carry
`publication-input-contracts`, and two record the 8.0.6 Change's archive (`88a7d5b7`, `c04560a4`). The
publication-input work makes the release publisher refuse a GitLab API base that names no host, an invalid port,
credentials, a query or a fragment, and makes `both` name every missing input before it publishes to either Forge.
No file under `src/` or the installed payload's `pyproject.toml` changed, so this release ships release tooling
rather than new proxy behaviour. The standing supply policy asks a release to refresh the declared supply, and the
refresh moves the runtime's `cyclopts` and `filelock`.

## What Changes

- `VERSION` becomes 8.0.7, and `## [8.0.7] - 2026-12-12` records the publication-input fix.
- The readings at the release head reported six moves due across two reads — five at 2026-12-11T23:34:06Z, and
  `filelock` 4.4.2 to 4.5.0 at 23:48:31Z — and this release takes all six: `cyclopts` 5.7.3 to 5.7.4, `filelock`, ruff
  0.17.6 to 0.17.7, ty 1.3.0 to 1.4.0, Renovate 45.25.3 to 45.28.5, and three `uv.lock` entries. ruff (pre-1.0),
  the Renovate image and the lock-only distlib (pre-1.0) are admitted deliberately in D2, as the release-governance
  spec requires; the ty move needed one annotation repaired. `cyclopts` 5.7.5 and Renovate 45.30.2 are newer and
  still inside the release age; the reading keeps that fact.
- The predecessor fixture's admission runs locally against the published 8.0.6 asset before the proof.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release carries is stated by
`publication-input-contracts`.

## Impact

The payload is 8.0.6's plus the `cyclopts` and `filelock` releases (`cyclopts` 5.7.3 and `filelock` 4.4.2 at 8.0.6; 5.7.4
and 4.5.0 here), so the native asset differs from 8.0.6's in `VERSION` and those two packages; neither changes the
proxy's interface. ruff and ty are quality-only and do not ship; `requires-python` stays `>=3.14,<3.15`.
