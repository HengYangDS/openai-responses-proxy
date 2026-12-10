# Proposal

## Why

Task 4.7 of the archived `terminal-product-convergence` left its final acceptance
to a Change of its own: `performance-budgets`, opened after the redesign's
release (DR-0006's amendment of 2026-11-26). Its text at `b0d85050` closes the
task "when the performance session passes the budgets of
`.config/checks/performance/policy.toml` on the frozen candidate, locally and in
the hosted performance job"; task 12.1 declared that these budgets are 4.7's
measure and 12.2 dropped hot-path profiling unless a budget misses.

The measure exists: the `performance` Nox session builds the native candidate,
installs one private generation, measures with pyperf at the declared process,
value and sample counts, verifies every metric against the budget, and retires
the generation. GitHub's `performance` job and GitLab's `verify-performance`
run the same session on every qualifying head. What has never been recorded is
the acceptance itself, bound to one exact product candidate.

## What Changes

- Run `nox -s performance` on the frozen candidate at this Change's head, under
  one host ticket, with the results kept in the ignored `build/` directory.
- Read the hosted performance job for the same product candidate and record it.
- Record the accepted result as an amendment to
  `docs/decisions/dr-0006-semantic-fit-before-framework-adoption.md`, naming the
  measured values, the budgets, and the exact commits and runs.

No product code, gate, workflow, budget, release asset or client-facing
behaviour changes. If a budget misses, 12.2's profiling reopens before any
change, and this Change then carries the fix and a second measurement.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The requirement "Performance claims are reproducible and budgeted" already
states how acceptance measures and what it must reject; `.openspec.yaml` sets
`skip_specs`.

## Impact

`docs/decisions/dr-0006-semantic-fit-before-framework-adoption.md` gains one
amendment; the Change's own record carries the task states. Raw measurement
output stays in the ignored `build/` directory until the decision closes. The
product candidate is unchanged by this Change: its source is byte-identical to
its base, which the record proves with an empty diff. Out of scope: re-tuning
any budget, lifecycle timing, other platforms, and profiling unless a budget
misses.
