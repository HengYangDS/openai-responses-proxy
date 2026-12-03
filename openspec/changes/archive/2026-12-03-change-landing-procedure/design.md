## Context

Facts read on 2026-12-02 and 2026-12-03:

- **The check and the proof overlap.** `.ethos/profile.toml` declares two proof gates: `python-quality`
  (`kind = "static"`) runs `nox -s quality`, and `python-matrix` (`kind = "test"`) runs
  `nox -s coverage tests-3.13 tests-3.14`. `noxfile.py`'s `full` session, which `mise run check` runs, notifies
  `governance`, `quality`, `coverage` and the `tests` session of each later Python. Only `governance` is outside those
  two gates. The requirement "Quality policy has explicit owners" in the ci-diagnostics specification has static
  gates run before the proof is admitted to the host and every behavior run inside it.
- **Several documents state the procedure.** The Quality section of `docs/governance/release-and-change-policy.md`
  lists `nox -s full` as required local evidence. `AGENTS.md`, `README.md` and `CONTRIBUTING.md` list
  `mise run check`, and `tests/quality/test_verification.py` requires each of them to keep that line.
  `docs/operations/forge-operations.md` orders a landing on both peers: the proposal, its pull request's `Admission`,
  the closeout, then the published refs.
- **The dependency tasks check different inputs.** `mise run dependencies:check` validates only the Renovate policy;
  `mise run dependencies:inspect` extracts the inventory from the manifests and locks the policy reads. The policy's
  Dependency maintenance section names both.
- **Durations of one landing**, for `dc0600f5`: pull request 240 passed `Admission` 25 min 45 s after it opened
  (09:54:44Z to 10:20:29Z); GitLab pipeline 20256 took 12 min 17 s; GitHub's `dev` runs for the four heads before it
  took between 8 min 32 s and 10 min 13 s.
- **A published ref is not a passed run.** GitHub's `dev` named `dc0600f5` from 13:15:23Z while its run 46889515676
  had not passed: a macOS job was not acquired by a hosted runner in three attempts.

## Goals / Non-Goals

**Goals:**

- The repository's documents agree on what a Change runs, and no local command repeats the proof's sessions.
- A landing is counted on each Forge from that Forge's own runs.

**Non-Goals:**

- Weaken any gate. The proof runs every declared gate, and both Forges run their hosted verification.
- Copy ETHOS's own gates, or the tools behind them, into this repository. They change with ETHOS releases.
- Change the order of the two Forges' rounds (D2).
- Track the session scripts that drive a landing.

## Decisions

### D1. A Change's proof stands in for `full`; `governance` runs before it

The policy keeps `nox -s full` as the whole-tree verification and adds that, for a Change, the ETHOS full proof stands
in for it, with `governance` run in addition. `CONTRIBUTING.md` gives the order: `governance` before the proof is
queued, and the two dependency tasks when the Change edits the policy or an input it reads, so that a failure costs
seconds instead of a queued proof. `quality` needs no separate run: it is the proof's static gate, which runs before
the proof is admitted to the host. `AGENTS.md` and `README.md` keep `mise run check` and point to the order.

Alternatives considered:

- Keep `check` and skip the proof. Rejected, because the proof's attestation is what landing and archiving read.
- Declare `governance` as a second static proof gate, so that the proof alone covers `full` and no separate command
  remains. Not taken here: it changes the proof's gate set, and the verification provider that this repository's
  gates use reads Python quality reports; whether it accepts the governance session has not been measured. This is
  where the extension joins, in `.ethos/profile.toml`.

### D2. The Forge order stays; a landing is complete on a peer when that peer's runs pass

`forge-operations.md` keeps its order and gains a last step: a landing is complete on a peer once that peer's CI runs
for every ref published in step 3 have passed; a published ref alone is publication. This states for reporting what
the release-governance specification already requires for promotion.

Alternative considered: start GitLab's `dev` round together with the GitHub proposal. With the durations above, the
documented order takes about 38 minutes (25.8 + 12.3, the GitLab pipeline being longer than each GitHub `dev` run),
and the overlapping one between 34.3 and 36.0 (25.8 plus a GitHub `dev` run), so the overlap saves between 2.1 and 3.8
minutes. A failure seen only on GitHub would then leave GitLab's `dev` ahead of GitHub's until a forward fix.
Rejected.

### D3. Each statement goes to its owner

The policy owns what evidence a Change needs, `CONTRIBUTING.md` owns what a contributor runs and in what order, and
`forge-operations.md` owns the Forge order and when a landing counts. The others link to them instead of repeating
them. `openspec/config.yaml`'s task rules already require a Change's tasks to carry its verification and are not
changed.

## Risks / Trade-offs

- **The session lists could drift.** If a later Change adds a session to `full` but not to the proof's gates, the
  policy's sentence becomes wrong. That Change touches `noxfile.py` or `.ethos/profile.toml`, and its review reads this
  paragraph; no test binds the two lists today, and this Change adds none. The alternative in D1 would remove the risk.
- **A Forge can stay red without a product fault.** The landing is then reported as published but not complete on
  that peer until a later head's run passes there.
