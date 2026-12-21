# Proposal

## Why

Thirteen Changes landed on `dev` since tag `v8.0.11` (`82c6bf72`): the
2026-12-17 whole-repository review plan P1–P7 and the review cadence note. They
carry encrypted agent degradation, lifecycle error boundaries, fail-closed
proofs, transaction recovery, protocol correctness, relay robustness and
observability, serving runtime hardening, supply and CI engineering, and the
whole-repository review cadence. `VERSION` still names 8.0.11, and `CHANGELOG.md`
names a release that does not exist until it is published.

The supply reader at the release head reports no move due and seven held, at
2026-12-21T01:00:50Z.

## What Changes

- `## [8.0.12] - 2026-12-21` opens under an empty `## [Unreleased]` in
  `CHANGELOG.md`, recording what the Changes since 8.0.11 changed and what the
  supply refresh held. `VERSION` moves to 8.0.12.
- `docs/evidence/supply-reading.json` is rewritten after the release refresh, so
  the recorded reading names the tree as it stands.
- The predecessor fixture's admission runs locally against the published 8.0.11
  asset before publication, as a Change that sets a new `VERSION` requires.

Not breaking. Out of scope: the seven held supply rows; `HengYangDS/ethos`,
which moves by its own rule; upgrading the proxy installed on this host, which
the owner authorized separately.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release
records is stated by the Changes it carries.

## Impact

The payload is the 8.0.11 payload with the Changes since then: `src/` changed
40 files since `v8.0.11`, while the CLI surface, wire protocol, storage layout
and loopback boundary are unchanged. No dependency pin moves.
