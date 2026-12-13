# Tasks

## 1. State the rule

- [x] 1.1 Add the requirements. Done when
      `openspec/changes/test-liveness-bound/specs/quality-boundaries/spec.md`
      carries both requirements with five scenarios and
      `openspec validate --all --strict` reports 10 passed, 0 failed. Done on
      `d2b001db`-based heads; the first draft's single requirement was refused for
      running past 500 characters and was split, and the review showed the first
      requirement was stricter than the tree, so it now names the case where the
      product exposes no observation.
- [x] 1.2 State it where a contributor reads it. Done when the "Change method"
      section of `CONTRIBUTING.md` has one bullet that names both requirements,
      `LIVENESS_SECONDS`, the file that declares it, and where the specification
      states the observations.
- [x] 1.3 Make the constant point at its source of truth. Done when the comment
      above `LIVENESS_SECONDS` in `tests/serving/handoff/fixtures.py` names the
      requirements, keeps that suite's numbers, and states the hosted records
      correctly — 0.672 s on a 0.4 s budget (2026-12-12) and the 1.8 s remaining
      of a 5 s budget (2026-11-07), not a 0.4 s budget.
- [x] 1.4 Say where the bound is the only separation. Done when the stalled
      reader, the stalled lookup and the reused connection each state in their own
      comment that their product exposes no armed timeout, and the reconnect
      test's own bound states the headroom it covers. No assertion changes.
- [x] 1.5 Write the reading in the accepted layout. Done when
      `tools/quality/supply.py` emits the layout `source-format` accepts, a
      regression in `tests/quality/test_supply.py` compares that output with the
      formatter's form, and rewriting the tracked reading leaves it byte-identical.

## 2. Verify the change

- [x] 2.1 Answer one independent review of the whole change. Done when every
      finding is answered in code or in `design.md`. The review of `4ec4d6c5` found
      four Important findings — a requirement stricter than the tree, a
      misattributed hosted record, a task citing the wrong head, and the supply
      writer's layout — and four Minor; `design.md` records each answer.
- [x] 2.2 Run `mise run check` on the head this record closes. Done when it exits 0
      and the receipt names that head. The ETHOS full proof covers the archived head
      and is the land gate; its attestation goes to the pull request and the ledger
      rather than to a task here, because a task ticked after the proof would itself
      be a head the proof does not cover. On `857b5068` it exited 0 under one host
      ticket: 3163 passed, 5 skipped, 112 deselected in 178.78 s, coverage session
      success, `dependencies:check` rc=0 (queued 00:15:34Z, admitted 00:20:59Z,
      released 00:24:29Z; `check-857b5068.log`).
