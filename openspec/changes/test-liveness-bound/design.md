# Design

## Context

Read on 2026-12-12 in `dev` at `d2b001db`, the head that archived Change
`wall-clock-liveness-bounds`.

Nine assertions in **seven** test files — six non-native and one native — bounded
a product budget with a wall-clock comparison. That Change gave all nine one
constant, `LIVENESS_SECONDS = 2.0` in `tests/serving/handoff/fixtures.py`, and
asserted each budget where it is armed. The rule the constant carries lives today
in one comment in that fixture and in the archived Change's own design. Neither is
a carrier a reviewer cites when a new test arrives.

Two hosted failures are the record the rule rests on, and they are different
events:

| Date       | Where                                  | Budget | What happened                                                                                                                                                              |
| ---------- | -------------------------------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-12-12 | GitHub run 48918968835, dev push       | 0.4 s  | `elapsed < 0.55` measured 0.672 s while the 504 and `upstream_deadline_exceeded` assertions passed                                                                         |
| 2026-11-07 | PR 196, hosted Windows Python 3.13 job | 5.0 s  | `test_verified_tls_cannot_refund_time_spent_connecting` charged 3.2 s to connecting, leaving 1.8 s as a real socket timeout, and the loaded runner's handshake took longer |

The second is recorded in `7fcde334`, whose own message says the test proves
budget arithmetic, not runner speed. It is the reason a wall-clock number cannot
be the thing a budget assertion rests on.

The nine budgets run from 0.04 s to 1.0 s, so the 2.0 s constant leaves between
1.0 s and 1.96 s of headroom. Two seconds is the predecessor's choice, made as "at
least one second of headroom for every budget", not a measurement of the Windows
pause: a 1.8 s pause would exceed the 1.6 s that the 0.4 s row has today. That
gap is exactly why the second requirement asks a test near the constant to
declare its own bound.

Three of the nine — the stalled reader, the stalled lookup and the reused
connection — separate the refused path from the accepted one by liveness alone.
Their products expose no armed timeout to assert, and the predecessor's design
says so: "[o]nly the bound refuses it, by about 3 s" for the reused connection.
One test, `test_frozen_reconnect_header_acquisition_obeys_stream_deadline`, keeps
`elapsed < 3` because its budget is 2.0 s and the shared constant would be
stricter than the product's own bound.

## Goals / Non-Goals

**Goals:**

- One semantic owner for the rule, in `quality-boundaries`, the capability that
  already owns what a test's assertions are for.
- One sentence in `CONTRIBUTING.md` where a contributor writing a test reads it.
- The fixture keeps the constant and points at the requirement instead of
  restating a rule that lives nowhere else.
- The three tests whose liveness bound is the only separation say so in their own
  comments, so a later reader can tell that choice from an omission.
- The supply reading's layout is written by the tool that owns it, not patched by
  hand afterwards.

**Non-Goals:**

- A check that rejects a new tight assertion. Deciding which elapsed comparisons
  are liveness bounds and which are tolerances needs per-site judgement, the spec
  forbids admitting files by a historical forbidden-item list, and a checker that
  guesses would refuse honest code.
- Changing `LIVENESS_SECONDS`, any assertion, or any product code.
- Governing product-internal timing arithmetic, which keeps its own budget tests.

## Decisions

### D1: The requirement belongs to `quality-boundaries`

That capability already states what a test's assertions are for — "Tests SHALL
use names and assertions as their behavior contract" — and which concerns are
evaluated in which role. A second capability for two requirements would give the
same reader two places to look.

### D2: The first requirement says what the tree does, including its exceptions

The predecessor's nine tests assert most budgets where they are armed, but three
of them cannot: their products expose no armed timeout, so the liveness bound is
the separation. A requirement that said "assert the budget where it is armed"
without that clause would be false about this repository on the day it was
written, and the exception is what a future test author most needs to read. The
requirement therefore names both cases and asks the exception to be stated in the
test's own comment, which is the one place that can carry "there is nothing to
assert here" without inventing an observation.

### D3: The second requirement states liveness and its headroom

The elapsed bound is compared with one declared bound for the suite, read from a
clock the test does not patch. The predecessor found a live violation of the
second half: the stalled-TLS assertion read `elapsed` from the monotonic clock the
test patches, so its bound could never fail. A test whose budget leaves less
headroom than the declared bound declares its own and states the headroom it
covers; the one existing case, the 2.0 s reconnect bound, states the predecessor's
one-second rule.

The draft of this design named a "budget class", which nothing in the tree
defines; the requirement now says "one bound declared for the suite" and the
scenario names the headroom, both of which a reader can check.

### D4: The supply writer is fixed where it writes

`tools/quality/supply.py` writes the reading with `json.dumps(..., indent=1)`.
The accepted `docs/evidence/supply-reading.json` is Prettier's two-space layout,
and `indent=2` reproduces it byte for byte (verified: 15,156 bytes both ways,
`indent=1` gives 13,699). The mismatch has been patched by hand three times —
`190bf80c`, `04985d3d` and `22a9fc3f`, the last one inside this Change, whose
first proof failed on `source-format` because of it. A fourth hand patch would be
the same defect again, so the writer emits the accepted layout and a regression
compares its output with the formatter's form.

### D5: Carriers point at the requirement and keep only their own detail

The requirement, `CONTRIBUTING.md` and the fixture each stated the same
four-observation list in the draft; the fixture did so with a different meaning
("or takes longer than this bound"), which is how the contradiction between them
survived a reading. Now the specification owns the list, `CONTRIBUTING.md` names
the requirement, the constant and where each is read, and the fixture keeps only
the numbers of its own suite.

## Risks / Trade-offs

- **A stated rule without a check can be ignored.** Accepted: the alternative is a
  checker that cannot separate a liveness bound from a tolerance, and a false
  refusal costs a contributor a retry. The mitigation is placement — the bullet
  sits in the change method beside "add a failing regression before changing
  behavior", which the same reader already follows.
- **The exception clause could be read as permission to skip an assertion.** It
  requires the test's comment to say why no observation exists, which is a
  statement a reviewer can refuse; without it the requirement would simply be
  false for three of the tests it governs.
- **Fixing the writer changes a tracked tool's output layout.** The reading is
  the only file it writes, its content is unchanged, and the regression compares
  the whole file, so a wrong layout is refused rather than discovered by the next
  proof.
- **The headroom scenario says "less headroom" without a number.** The design
  records the numbers instead — budgets up to 1.0 s share the 2.0 s constant, and
  a budget near 2.0 s declares its own — because a ratio here would be a
  threshold the canonical policy has not derived from a risk.

## Migration

No product code, assertion, release artifact or supported platform changes.
`VERSION` and the published 8.0.7 stay as they are. The specification, three
guides and eight test comments change; the supply writer changes its output
layout for one file without changing that file's content. Reverting the Change
removes the statements and restores the writer, and nothing downstream depended
on either.

## Review

One independent review read the whole change at `4ec4d6c5` and found four
Important findings and four Minor. Each is answered here; the numbers are the
review's numbering.

1. **The first requirement was stricter than the tree.** It forbade resting on an
   elapsed comparison, while three tests — the stalled reader, the stalled lookup
   and the reused connection — separate the refused path by liveness alone. The
   requirement now admits that case and asks the test's comment to say why no
   observation exists, and the three tests carry that sentence (D2, task 1.4).
   The sentences claiming "the tests already follow it" are gone from the proposal,
   the design and the integrity claim in D2.
2. **The Windows record was misattributed.** The row said 2026-12-11, a 0.4 s
   budget and a 1.4 s overshoot; the record is `7fcde334`, 2026-11-07, a 5 s
   budget of which the handshake had 1.8 s left. The design's table, the proposal
   and the fixture comment now state the record, and the claim that this is why the
   constant is 2.0 s is replaced by the predecessor's own headroom rule.
3. **Task 2.1 cited a head no proof covered.** It named `mise run check` on
   `a7656b19`, while the archived head was `4ec4d6c5` and its proof had failed. The
   task now asks for both gates on the head this record names, and the re-proved
   head is written there when it passes.
4. **The supply writer still emits the refused layout.** `indent=1` became
   `indent=2`, verified to reproduce the tracked reading byte for byte, with a
   regression that compares the written file with the formatter's (D4, task 1.5).
5. **The own-bound test states no delay.** The scenario now asks for the headroom
   the bound covers, and the reconnect test's comment states it: 3 s is the 2.0 s
   budget plus the suite's one-second rule.
6. **"Six files" was wrong.** Seven files hold the nine assertions, six non-native
   and one native; the design says so.
7. **`CONTRIBUTING.md` did not name `LIVENESS_SECONDS`.** It does now.
8. **Three carriers restated one list.** The specification keeps the observation
   list; `CONTRIBUTING.md` and the fixture point at it and keep only their own
   detail (D5).
9. **"Budget class" was undefined.** The requirement says "one bound declared for
   the suite" and the scenario names the headroom, both checkable.

Two nits were left as they stand: the archive directory's date is the Change's
day while `.openspec.yaml` records the creation date (precedent in
`2026-12-10-python-3-14-11`), and the reading's `root` field records the lane it
was taken in (the pre-existing pattern for every recorded reading).
