# Design

## Context

Read on 2026-12-12 in `dev` at `d2b001db`, the head that archived Change
`wall-clock-liveness-bounds`.

Nine tests in six files bounded a product budget with a wall-clock assertion;
that Change gave all nine one constant, `LIVENESS_SECONDS = 2.0` in
`tests/serving/handoff/fixtures.py`, and asserted each budget where it is armed.
The rule the constant carries lives today in one comment in that fixture and in
the archived Change's own design. Neither is a carrier a reviewer cites when a
new test arrives.

Two hosted failures are the measurement the rule rests on:

| Date       | Run                | Assertion                      | Measured    | Overshoot   |
| ---------- | ------------------ | ------------------------------ | ----------- | ----------- |
| 2026-12-12 | GitHub 48918968835 | `elapsed < 0.55`, 0.4 s budget | 0.672 s     | 0.122 s     |
| 2026-12-11 | Windows runner     | a 0.4 s handshake bound        | above 1.8 s | above 1.4 s |

The second is the larger: it is why the shared constant is 2.0 s rather than a
tighter number, and why the rule cannot say "one second of headroom" and stop —
a test whose own budget approached the constant would need its own declaration.

The budgets the nine tests guard run from 0.04 s to 1.0 s, so the constant
leaves between 1.0 s and 1.96 s of headroom today. One test,
`test_frozen_reconnect_header_acquisition_obeys_stream_deadline`, keeps
`elapsed < 3` because its budget is 2.0 s and the shared constant would be
stricter than the product's own bound.

## Goals / Non-Goals

**Goals:**

- One semantic owner for the rule, in `quality-boundaries`, the capability that
  already owns what a test's assertions are for.
- One sentence in `CONTRIBUTING.md` where a contributor writing a test reads it.
- The fixture keeps the constant and points at the requirement instead of
  restating a rule that lives nowhere else.

**Non-Goals:**

- A check that rejects a new tight assertion. The test for "is this comparison a
  liveness bound or a tolerance" is per-site judgement: `pytest.approx(0.03)`
  around a recorded timeout, `time.sleep(0.05)`, and `elapsed < 3` for a 2.0 s
  budget are all legitimate and all look like the defect from the outside. The
  spec forbids admitting files by a historical forbidden-item list, and a checker
  that guesses would fail on honest code.
- Any change to `LIVENESS_SECONDS`, to an existing test, or to product code.
- Governing product-internal timing arithmetic, which keeps its own budget tests.

## Decisions

### D1: The requirement belongs to `quality-boundaries`

That capability already states what a test's assertions are for — "Tests SHALL
use names and assertions as their behavior contract and SHALL NOT be required to
duplicate that contract in ornamental docstrings" — and which concerns are
evaluated in which role. A second capability for one requirement would give the
same reader two places to look.

Alternative rejected: a new `test-timing` capability. One requirement does not
carry a capability name, and the adjacent rules (coverage, pytest idioms) live in
`quality-boundaries` already.

### D2: The requirement is written as four positive obligations

Each is decidable by reading a test:

1. a measured elapsed time is compared with a bound declared once for the tests
   that share its budget class, never with the budget itself;
2. the budget is asserted where the product arms it — the status, the error code,
   the timeout the connection or stream carries, or a clock the test steps
   itself;
3. the elapsed bound is read from a clock the test does not patch, so the
   assertion can fail;
4. a test whose own budget is not far below its class's declared bound declares
   its own, and that declaration states the recorded runner delay it covers.

Obligation 3 exists because the archived Change found a live instance of its
violation: the stalled-TLS assertion read `elapsed` from the monotonic clock that
test patches, so its bound could never fail. Obligation 4 exists because a single
constant cannot serve a budget that approaches it, and the repository already has
one such test.

### D3: The rule is stated once, and other carriers point at it

`CONTRIBUTING.md` gets one bullet naming the requirement and
`LIVENESS_SECONDS`; the fixture's comment keeps its operational detail (which
budgets, how much headroom) and gains the requirement's name as its source. No
carrier restates another's sentence: the spec states the obligation, CONTRIBUTING
tells a contributor where to look, and the fixture says what its number covers.

## Risks / Trade-offs

- **A stated rule without a check can be ignored.** Accepted: the alternative is
  a checker that cannot separate a liveness bound from a tolerance, and a
  false refusal costs a contributor a retry. The mitigation is placement — the
  bullet sits in the change method beside "add a failing regression before
  changing behavior", which the same reader already follows.
- **Four obligations can be read as four independent vetoes.** Mitigated by
  writing them as one requirement with scenarios: a test that asserts its budget
  where armed and uses the class bound satisfies all four, and that is what the
  nine existing tests do.
- **Obligation 4 has no number.** "Not far below" is judgement. The alternative —
  a ratio — would be a threshold the canonical policy has not derived from a risk,
  which `quality-boundaries` prohibits. The design records the numbers instead:
  budgets up to 1.0 s share the 2.0 s constant, and a budget near 2.0 s declares
  its own.

## Migration

C0: no code, configuration or released artifact changes. The requirement
describes the state `d2b001db` already has, so there is nothing to migrate and
nothing to roll back; reverting the Change removes three documents' worth of
statement and no behavior.
