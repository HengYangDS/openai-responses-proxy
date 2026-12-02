## Why

The release policy lists `nox -s full` as required local evidence, and `AGENTS.md`, `README.md` and `CONTRIBUTING.md`
name `mise run check`, which runs it. A Change is also proved by its ETHOS full proof, whose gates run the same
`quality`, `coverage` and `tests` sessions. No document says how the two relate, so a Change that follows all of them
runs those sessions twice; on 2026-12-01 one lane spent 11 minutes on the check before its proof.

`docs/operations/forge-operations.md` orders a landing up to the publication of its refs and stops there. The
release-governance specification already requires a failed `dev` run to block promotion, but no document says that a
landing is complete on a peer only after that peer's runs have passed.

## What Changes

- The release policy states that a Change's ETHOS full proof stands in for `full`, with `governance` run in addition.
- `CONTRIBUTING.md` states what a Change runs before its proof is queued: `governance`, and the dependency tasks when
  it edits the dependency proposal policy or an input it reads. `AGENTS.md` and `README.md` point to that order.
- The landing order in `docs/operations/forge-operations.md` ends with each peer's CI runs for the refs it published:
  the landing is complete on a peer once those runs have passed.

No product behavior changes, and no gate is removed: the proof and both Forges' hosted verification still run.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: a Change's local checks do not repeat its proof, and a landing is complete on each Forge from
  that Forge's own runs.

## Impact

- `docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`, `AGENTS.md`, `README.md`,
  `docs/operations/forge-operations.md`.
- Out of scope: the gates that ETHOS runs on its own, which ETHOS owns; the order of the two Forges, which stays as
  documented; and the session scripts that drive a landing, which are not tracked source.
