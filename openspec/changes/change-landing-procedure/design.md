## Context

Facts read on 2026-12-02 and 2026-12-03:

- **The check and the proof overlap.** `.ethos/profile.toml` declares two proof gates: `python-quality` runs
  `nox -s quality`, and `python-matrix` runs `nox -s coverage tests-3.13 tests-3.14`. `noxfile.py`'s `full` session,
  which `mise run check` runs, notifies `governance`, `quality`, `coverage` and the `tests` session of each later
  Python. Only `governance` is outside those two gates. The `quality` session took 4 seconds on `dc0600f5`.
- **Three documents own the procedure.** The Quality section of `docs/governance/release-and-change-policy.md` lists
  `nox -s full` as required local evidence. `CONTRIBUTING.md` tells a contributor to run `mise run check`.
  `docs/operations/forge-operations.md` orders a landing on both peers: the proposal, its pull request's `Admission`,
  the closeout, then `dev` on each peer.
- **Durations of one landing**, for `dc0600f5`: pull request 240 passed `Admission` 25 min 45 s after it opened
  (09:54:44Z to 10:20:29Z); GitLab pipeline 20256 took 12 min 17 s; GitHub's `dev` runs for the four heads before it
  took between 8 min 32 s and 10 min 13 s.
- **A published ref is not a passed run.** GitHub's `dev` ref named `dc0600f5` from 13:15:23Z, while its `dev` run
  46889515676 failed twice because a macOS job never received a runner. The same jobs had passed on pull request 240.

## Goals / Non-Goals

**Goals:**

- The repository's documents agree on what a Change runs, and no command repeats the proof's long sessions.
- A landing is reported on each Forge from that Forge's own `dev` run.

**Non-Goals:**

- Weaken any gate. The proof runs every declared gate, and both Forges run their hosted verification.
- Copy ETHOS's own gates, or the tools behind them, into this repository. They change with ETHOS releases.
- Change the order of the two Forges' rounds (D2).
- Track the session scripts that drive a landing.

## Decisions

### D1. A Change's proof stands in for `full`

The policy keeps `nox -s full` as the whole-tree verification and adds that, for a Change, the ETHOS full proof stands
in for it, with `governance` run beside it. `CONTRIBUTING.md` gives the order: `governance` and `quality` before the
proof is queued, plus `mise run dependencies:check` when a dependency input changes, so that a failure costs seconds
instead of a queued proof. `quality` therefore runs twice per Change, once before the proof and once inside it; that
repeat costs seconds and is the price of the early refusal.

Alternative considered: keep `check` and skip the proof. Rejected, because the proof's attestation is what landing
and archiving read.

### D2. The Forge order stays; a landing is complete per peer when that peer's `dev` run passes

`forge-operations.md` keeps its order and gains a last step: a landing is complete on a peer once that peer's `dev`
run for the head has passed; a published ref alone is publication. This states for reporting what the
release-governance specification already requires for promotion.

Alternative considered: start GitLab's `dev` round together with the GitHub proposal. With the durations above, the
documented order takes about 38 minutes (25.8 + 12.3) and the overlapping one about 36 (25.8 + 10.2, against 12.3 for
GitLab in parallel), so it saves about 2 minutes. A failure seen only on GitHub would then leave GitLab's `dev` ahead
of GitHub's until a forward fix. Rejected.

### D3. Each statement goes to its owner

The policy owns what evidence a Change needs, `CONTRIBUTING.md` owns what a contributor runs and in what order, and
`forge-operations.md` owns the Forge order and when a landing counts. Each links to the others instead of repeating
them. `openspec/config.yaml`'s task rules already require a Change's tasks to carry its verification and are not
changed.

## Risks / Trade-offs

- **The session lists could drift.** If a later Change adds a session to `full` but not to the proof's gates, the
  policy's sentence becomes wrong. That Change touches `noxfile.py` or `.ethos/profile.toml`, and its review reads this
  paragraph; no test binds the two lists today, and this Change adds none.
- **A Forge can stay red without a product fault**, as GitHub's macOS runner did on 2026-12-02. The landing is then
  reported as published but not complete on that peer, which is what happened.
