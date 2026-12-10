# Design

## Context

The budget contract is `.config/checks/performance/policy.toml`: eight latency
budgets and two memory budgets, with `execution` naming six processes, eight
values and three warmups per metric, a 95th percentile and minimum sample
counts, and `startup-to-ready` as the one metric that launches the packaged
payload. `noxfile.performance` builds the native candidate, and
`tools.performance.measurement.measure` installs one private generation,
prewarms it outside every measurement, writes `latency.json` and `memory.json`,
runs `tools.performance.verify` against the policy, and retires the generation
after proving no private listener survived. See `proposal.md` for why the
acceptance is due.

## Goals / Non-Goals

**Goals**

- One acceptance of the declared budgets bound to an exact product candidate,
  with a local leg measured on this host and a hosted leg read from the hosted
  job that runs the same session.
- The accepted values and their evidence named where the repository keeps such
  facts: the decision record and this Change.

**Non-Goals**

- Re-tuning any budget, or measuring lifecycle timing and other platforms (12.1
  leaves those out).
- Hot-path profiling, unless a budget misses; then 12.2 reopens before any
  change.

## Decisions

### D1: The session's own verify is the measure

The `performance` session runs the benchmark, the memory measurement and
`tools.performance.verify` against `policy.toml`, and fails on any metric above
its budget. No parallel script or ad-hoc measurement becomes a second
authority; the acceptance cites the session's output.

### D2: Acceptance binds the product candidate, not the documentation

A docs-only Change leaves the product source byte-identical to its base, which
an empty `git diff <base> -- src tools` proves. The hosted leg is therefore the
hosted performance job that ran the same session on that identical product
source; the head's own hosted job re-runs the measure when the Change lands,
and both run identities are recorded. Rejected: opening a pull request before
the archive only to trigger the hosted job — it would invert the landing order
for no additional measurement.

### D3: The record lives with the decision

DR-0006 owns why the budgets and their acceptance exist; the amendment names
the measured values, the budgets, the commits and the runs. Raw JSON and logs
stay in the ignored `build/` directory until the decision closes, as the
evidence policy's retention table says.

### D4: A miss reopens profiling before any change

If any metric exceeds its budget, 12.2's profiling identifies the bottleneck
first; the acceptable response is the measured fix, never a weakened budget or
a weaker correctness, portability or lifecycle guarantee. The Change then
carries the fix and a second measurement instead of an acceptance.

## Risks / Trade-offs

- **Host noise moves absolute latency** (the policy states this as its
  false-positive cost) → the session's repeated samples, percentile and
  minimum counts answer it, and the accepted values are distributions, not one
  wall-clock reading.
- **The local host is a laptop and the hosted runner differs** → both legs are
  recorded; a pass here does not claim another hardware class, which 12.1 puts
  out of scope.
- **A different payload identity would invalidate the hosted leg** → the diff
  proof is taken at the exact commits named in the amendment, not assumed.

## Migration Plan

Nothing is deployed. Rollback: revert the amendment; no state, payload or client
configuration is involved.

## Open Questions

None.
