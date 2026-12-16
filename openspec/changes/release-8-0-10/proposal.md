# Proposal

## Why

Eight commits wait on `dev` since tag `v8.0.9` (`3720b7ff`), 10 files and
+419/−20 at `acc9444f`. They carry one archived Change, `relay-hygiene-followup`,
which changes proxy behaviour: a cooling origin is now refused before the
request body is read, and the retry log counts transient retries against the
attempts the loop allows. That behaviour reaches users only through a release.

The supply reader at the release head reports six moves due and three held, at
2026-12-16T01:37:05Z: `filelock` 4.5.3 → 4.6.1, `pyyaml` 6.0.4 → 6.0.5, `prettier`
3.10.2 → 3.10.3, the Renovate image 45.32.4 → 45.35.2, `jdx/mise-action` 5.6.0
→ 5.6.1, and three entries of uv's lock under its own age.

## What Changes

- `VERSION` becomes 8.0.10, and `## [8.0.10] - 2026-12-16` opens under an empty
  `## [Unreleased]` in `CHANGELOG.md`, recording what `relay-hygiene-followup`
  changed and what the supply refresh moved.
- The release head takes every move the reader admits: `filelock` 4.6.1 and
  `pyyaml` 6.0.5 in `pyproject.toml`, uv's lock refreshed under its age,
  `prettier` 3.10.3 with npm's lock, the Renovate image 45.35.2 by the registry's
  digest, and `jdx/mise-action` 5.6.1 by its commit.
- `docs/evidence/supply-reading.json` is rewritten after the moves, so the
  recorded reading names the tree as it stands.
- The predecessor fixture's admission runs locally against the published 8.0.9
  asset before publication, as a Change that sets a new `VERSION` requires.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour in this release is
stated by `relay-hygiene-followup`, which it records above.

## Impact

The payload is 8.0.9's plus the relay change, `filelock` 4.6.1 and `VERSION`.
The relay change alters what a client receives when its origin is cooling. A
Responses request is refused before its body is read, and the refusal now
closes the connection, with the same status (503 or 429), error code and
`Retry-After` as before; it no longer counts toward `responses_received`,
`request_sanitized`, `large_request` or the sanitization record. A model
catalog request to a cooling origin is now refused too; in 8.0.9 it reached the
upstream regardless. `pyyaml`, `prettier`, the Renovate image, `jdx/mise-action`
and the three uv lock entries (`platformdirs`, `python-discovery`, `virtualenv`,
which come in through Nox) are tooling and do not ship.
