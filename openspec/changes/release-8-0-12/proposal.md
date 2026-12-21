# Proposal

## Why

Thirteen Changes landed on `dev` since tag `v8.0.11` (`82c6bf72`): the
2026-12-17 whole-repository review plan P1–P7 and the review cadence note. They
carry encrypted agent degradation, lifecycle error boundaries, fail-closed
proofs, transaction recovery, protocol correctness, relay robustness and
observability, serving runtime hardening, supply and CI engineering, and the
whole-repository review cadence. `VERSION` still names 8.0.11, and `CHANGELOG.md`
names a release that does not exist until it is published.

The supply reader at the release head reports no move due and seven held at
2026-12-21T01:00:50Z: six mise-managed pins held by
`.config/checks/supply/policy.toml` until a toolchain Change admits them, and
`HengYangDS/ethos`, which publishes no stable release.

## What Changes

- `## [8.0.12] - 2026-12-21` opens under an empty `## [Unreleased]` in
  `CHANGELOG.md`, recording what the Changes since 8.0.11 changed, the
  dependency moves those Changes took, and what the supply refresh held.
  `VERSION` moves to 8.0.12.
- `docs/evidence/supply-reading.json` is rewritten after the release refresh, so
  the recorded reading names the tree as it stands.
- `docs/governance/release-and-change-policy.md` names the `[hold]` table in its
  supply section: a held pin records its admitted release and reason instead of a
  move, and removing its entry lets it move at the next refresh.
- The predecessor fixture's admission runs locally against the published 8.0.11
  asset before publication, as a Change that sets a new `VERSION` requires.

Not breaking. Out of scope: the six held pins, which move with a toolchain
Change; `HengYangDS/ethos`, which moves by its own rule; upgrading the proxy
installed on this host, which the owner authorized separately. A patch release
does not trigger the whole-repository review.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release
records is stated by the Changes it carries.

## Impact

The payload is the 8.0.11 payload with the Changes since then: `src/` changed
40 files since `v8.0.11`, while the CLI surface, wire protocol, storage layout
and loopback boundary are unchanged. This Change moves no dependency pin; the
thirteen Changes moved `cyclopts` to 5.8.1 and `filelock` to 4.7.0, both frozen
into the native asset, `ruff` to 0.17.8, `ty` to 1.5.0, the
`python:3.14.11-bookworm` release image digest, the uv lock's `argcomplete`,
`markdown-it-py`, `platformdirs`, `python-discovery` and `virtualenv`, and npm's
`brace-expansion` to 5.1.6.
