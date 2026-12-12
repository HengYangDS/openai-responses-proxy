# Proposal

## Why

Tests in this repository bound a sub-second product budget with a wall-clock
assertion, and the two quantities are different. The budget is what the product
arms inside its own deadline arithmetic; the wall clock is what the machine
happens to take, timer wakeups and scheduler delay included. A hosted runner
can overrun a budget by a large fraction without the product doing anything
wrong, and a hosted failure is a verdict that is never rerun
(`docs/operations/forge-operations.md`).

That already happened twice. On 2026-12-12 the GitHub dev push of `761354e7`
failed at `elapsed < 0.55` with 0.672 s measured on a 0.4 s exchange, while the
504 and `upstream_deadline_exceeded` assertions before it passed; on
2026-12-11 the same class failed on a hosted Windows runner, where a handshake
took longer than 1.8 s against a 0.4 s budget. Change
`wall-clock-liveness-bounds` (archived 2026-12-12, `d2b001db`) repaired the nine
assertions that had the shape and left one constant, `LIVENESS_SECONDS = 2.0` in
`tests/serving/handoff/fixtures.py`, carrying the rule in a comment.

A comment is not a rule the repository states. The next test that guards a
budget has nothing to read but the fixture, and the fixture is a test support
file, not a policy a reviewer cites.

## What Changes

- `openspec/specs/quality-boundaries/spec.md` gains one requirement: a test's
  elapsed bound states liveness, the product budget is asserted where it is
  armed, and the bound is read from a clock the test does not patch. It is the
  semantic owner of the rule other carriers point at.
- `CONTRIBUTING.md`'s change method states the rule in one bullet for the person
  writing the test, and names the fixture constant and the requirement.
- `tests/serving/handoff/fixtures.py` keeps `LIVENESS_SECONDS` and its comment,
  with the comment now citing the requirement rather than restating a rule that
  lives nowhere else.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-boundaries`: adds two requirements — a test asserts a product budget
  where the product arms it, and a test's elapsed bound states liveness.

## Impact

- Affected capability: `quality-boundaries`.
- No product code, no behavior, no release artifact and no supported platform
  changes. `VERSION` and the published 8.0.7 stay as they are.
- Not breaking: no existing test changes, because the Change states the rule the
  tests already follow.

## Non-goals

- A check that refuses a new tight assertion. Deciding which elapsed comparisons
  are liveness bounds and which are tolerances (a `pytest.approx` around a
  recorded timeout, a `time.sleep`) needs per-site judgement, and the spec
  forbids admitting files by a historical forbidden-item list. This Change states
  the rule and leaves its enforcement where the repository's existing review
  reads it — `CONTRIBUTING.md` and the review checklist.
- Changing `LIVENESS_SECONDS`, or any test that already asserts it.
- Governing timing assertions outside tests: product deadline arithmetic keeps
  its own budget tests, unchanged.
