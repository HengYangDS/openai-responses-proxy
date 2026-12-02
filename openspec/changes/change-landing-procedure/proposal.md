## Why

The release policy lists `nox -s full` as required local evidence, and `CONTRIBUTING.md` names `mise run check`, which
runs it. A Change is also proved by its ETHOS full proof, whose gates run the same `quality`, `coverage` and `tests`
sessions. Neither document says how the two relate, so a Change that follows both runs those sessions twice; on
2026-12-01 one lane spent 11 minutes on the check before its proof.

`docs/operations/forge-operations.md` orders a landing up to the publication of `dev` and stops there. The
release-governance specification already requires a failed `dev` run to block promotion, but no document says that a
landing is complete on a peer only after that run has passed. On 2026-12-02 a published `dev` ref was reported as a
landed Change while that peer's `dev` run had failed.

## What Changes

- The release policy states that a Change's ETHOS full proof stands in for `full`, with `governance` run beside it.
- `CONTRIBUTING.md` states what a Change runs before its proof is queued: the `governance` and `quality` sessions, and
  `mise run dependencies:check` when it touches a dependency input.
- The landing order in `docs/operations/forge-operations.md` ends with each peer's `dev` run: the landing is complete on
  a peer once that run has passed.

No product behavior changes, and no gate is removed: the proof and both Forges' hosted verification still run.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: a Change runs its long sessions once, and its landing is accepted on each Forge from that
  Forge's `dev` run.

## Impact

- `docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`, `docs/operations/forge-operations.md`.
- Out of scope: the gates that ETHOS itself runs before a proof, which ETHOS owns; the order of the two Forges, which
  stays as documented; and the session scripts that drive a landing, which are not tracked source.
