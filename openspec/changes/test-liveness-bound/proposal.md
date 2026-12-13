# Proposal

## Why

Tests in this repository bound a sub-second product budget with a wall-clock
assertion, and the two quantities are different. The budget is what the product
arms inside its own deadline arithmetic; the wall clock is what the machine
happens to take, timer wakeups and scheduler delay included. A hosted runner can
overrun a budget by a large fraction without the product doing anything wrong, and
a hosted failure is a verdict that is never rerun
(`docs/operations/forge-operations.md`).

That is on the record twice. On 2026-12-12 the GitHub dev push of `761354e7` (run 48918968835) failed at `elapsed < 0.55` with 0.672 s measured on a 0.4 s exchange,
while the 504 and `upstream_deadline_exceeded` assertions before it passed. On
2026-11-07 the hosted Windows Python 3.13 job of PR 196 failed
`test_verified_tls_cannot_refund_time_spent_connecting` with 504 against 200: the
test froze the clock and charged 3.2 s of a 5 s budget to connecting, so the
handshake got the remaining 1.8 s as a real socket timeout, and the loaded runner's
handshake took longer (`7fcde334`, whose own message concludes that the test proves
budget arithmetic, not runner speed).

Change `wall-clock-liveness-bounds` (archived 2026-12-12, `d2b001db`) repaired the
nine assertions in seven test files that had the shape and left one constant,
`LIVENESS_SECONDS = 2.0` in `tests/serving/handoff/fixtures.py`, carrying the rule
in a comment. A comment is not a rule the repository states: the next test that
guards a budget has nothing to read but a test support file.

## What Changes

- `openspec/specs/quality-boundaries/spec.md` gains two requirements. The first
  says a test asserts a product budget through the observation the product exposes
  — status, error code, the timeout the connection or stream carries, or a clock
  the test steps — and that where no such observation exists, the elapsed bound may
  be the separation and the test says so. The second says a test's elapsed bound
  states liveness, compared with one bound declared for the suite, read from a
  clock the test does not patch, and that a budget close to that bound declares
  its own and states the headroom it covers.
- `CONTRIBUTING.md`'s change method states the rule in one bullet for the person
  writing the test: it names both requirements, the constant
  `LIVENESS_SECONDS`, and the file that declares it.
- `tests/serving/handoff/fixtures.py` keeps the constant and its numbers, with the
  comment pointing at the requirements instead of restating them, and the Windows
  record corrected.
- The three tests whose liveness bound is the only separation — the stalled reader,
  the stalled lookup and the reused connection — say so in their own comments. The
  reconnect test's own `elapsed < 3` states the headroom it covers. No assertion
  changes.
- `tools/quality/supply.py` writes the reading in the layout the source-format gate
  accepts (`indent=2`, which reproduces the tracked file byte for byte) instead of
  the layout three landings have had to patch by hand, with a regression that
  compares its output with the formatter's.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-boundaries`: adds two requirements — a test asserts a product budget
  where the product exposes it, and a test's elapsed bound states liveness.

## Impact

- Affected capability: `quality-boundaries`.
- No product code, assertion, release artifact or supported platform changes.
  `VERSION` and the published 8.0.7 stay as they are.
- Comments and one tool's output layout change; the supply reading's content does
  not. The Change is not breaking: no test's assertions move and no product
  behavior is described differently.

## Non-goals

- A check that refuses a new tight assertion. Deciding which elapsed comparisons
  are liveness bounds and which are tolerances needs per-site judgement, and the
  spec forbids admitting files by a historical forbidden-item list.
- Changing `LIVENESS_SECONDS` or the budgets the tests guard.
- Governing timing assertions outside tests: product deadline arithmetic keeps its
  own budget tests, unchanged.
