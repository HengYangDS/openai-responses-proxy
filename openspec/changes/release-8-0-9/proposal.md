# Proposal

## Why

20 commits wait on `dev` since tag `v8.0.8` (`120d8f6b`), 40 files and
+784/−125 at `cc3ce763`. They carry three archived Changes —
`supply-refresh-dec14`, `docs-role-homes` and `supply-refresh-dec14b` — and no
file under `src/` changed, so this release ships tooling moves and documentation
rather than new proxy behaviour: the payload differs from 8.0.8's only by
`filelock` 4.5.3, `cyclopts` 5.7.6 and `VERSION`.

The supply reader at the release head admits two moves and holds seven:
`cyclopts` 5.7.5 → 5.7.6 and the Renovate image 45.32.1 → 45.32.4. A third
move is not in the reading because the reader does not read build labels:
`mise.lock` names the `cpython-3.14.11` build `20261208`, and the current build
is `20261211`, published 2026-12-11T16:06Z — well past the age.

## What Changes

- `VERSION` becomes 8.0.9, and `## [8.0.9] - 2026-12-15` opens under an empty
  `## [Unreleased]` in `CHANGELOG.md`, recording the three Changes and the
  supply moves.
- The release head takes the reader's two moves: `cyclopts` 5.7.6 in
  `pyproject.toml` with uv's lock refreshed under its age, and the Renovate
  image 45.32.4 by the registry's digest
  `sha256:0b350dc8bb728f27359c99cc414e8b44e3b99283afbd707596a3c4b011fd6722`.
- `mise.lock` moves the `cpython-3.14.11` build to `20261211` on every declared
  platform, with its checksums, through `mise lock`.
- `docs/evidence/supply-reading.json` is rewritten after the moves, so the
  recorded reading names the tree as it stands.
- The predecessor fixture's admission runs locally against the published 8.0.8
  asset before publication, as a Change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour in this release is
stated by the three Changes it records above.

## Impact

The payload is 8.0.8's plus `filelock` 4.5.3, `cyclopts` 5.7.6 and `VERSION`,
so no interface changes. The Renovate image is tooling; the interpreter build
changes every declared platform's lock entry, which the GitLab acceptance jobs
exercise.
