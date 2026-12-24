# Proposal

## Why

Changes landed on `dev` since tag `v8.0.12` (`d5d4b6bd`): screen output through one presentation module, isolation
of every repository Git subprocess, the ETHOS beta.18 pin and its nineteen reported gaps, the empty developer
placeholder in replayed history, and the ETHOS 0.2.0 move with its release-age exemption. `VERSION` still names
8.0.12, and `CHANGELOG.md` names no release for these Changes until it is published.

## What Changes

- `## [8.0.13] - 2026-12-24` opens under an empty `## [Unreleased]` in `CHANGELOG.md`, recording what the Changes
  since 8.0.12 changed and the one lock move the supply refresh took.
- `VERSION` moves to 8.0.13.
- `docs/evidence/supply-reading.json` is rewritten after the release refresh, so the reading names the tree as it
  stands.

Not breaking. A patch release does not trigger the whole-repository review. Out of scope: the held toolchain pins,
which move with a toolchain Change, and installing the released payload on this host, which the owner authorized
after the release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release records is stated by the Changes it
carries.

## Impact

The payload carries the Changes since 8.0.12: the command screen output of `status --json` and the other commands
is now indented, a replayed `developer` message of one empty `input_text` block no longer fails the request, and
the repository runs on ETHOS 0.2.0. The CLI grammar, wire protocol, storage layout and loopback boundary do not
change. The release refresh moved `pygments` to 2.21.1 in `uv.lock`.
