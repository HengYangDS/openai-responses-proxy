# Design

## Context

Read on 2026-12-12 in `dev` at `94edeeee`. Each row is a wall-clock assertion
that guards a product budget under two seconds; headroom is the bound minus the
budget, the time a loaded runner may add before an honest exchange fails.

| Test                                               | Budget | Bound  | Headroom |
| -------------------------------------------------- | ------ | ------ | -------- |
| `test_catalog_deadline.py` stalled native writer   | 0.04 s | 0.2 s  | 0.16 s   |
| `test_transport_deadline.py` slow framing          | 0.25 s | 0.65 s | 0.40 s   |
| `test_catalog_deadline.py` slow framing            | 0.25 s | 0.65 s | 0.40 s   |
| `native/test_recovery.py` frozen exchange          | 0.5 s  | 1.2 s  | 0.70 s   |
| `serving/handoff/test_control.py` stalled envelope | 0.2 s  | 1 s    | 0.80 s   |
| `test_downstream_deadline.py` stalled reader       | 1.0 s  | 2.0 s  | 1.00 s   |
| `test_transport_resolution.py` stalled lookup      | 0.3 s  | 1.5 s  | 1.20 s   |
| `test_connection_reuse.py` reused connection       | 0.3 s  | 1.5 s  | 1.20 s   |
| `test_transport_deadline.py` stalled TLS           | 0.4 s  | 2.0 s  | 1.60 s   |

The failure that started this, run 48918968835, overran a 0.15 s headroom by
0.122 s; `7fcde334` records a hosted Windows handshake that took longer than
1.8 s. The first five rows have less than one second.

## Goals / Non-Goals

**Goals:**

- Every wall-clock assertion in the nine rows above states one thing only, that
  the exchange returns rather than hanging, and passes whatever the runner's
  timer wakeup latency is: `elapsed < LIVENESS_SECONDS`.
- The budget each test guards stays proved by an assertion that does not depend
  on elapsed time, either an existing one (status, code, output, an armed
  timeout) or the recording wrapper of D3.

**Non-Goals:**

- No product change: the deadline arithmetic, the armed timeouts and the
  readiness of each exchange stay as they are.
- Not every tight assertion in the suite. The measurements under
  `tests/performance` and the deadlines that run against a live released
  executable outside these rows are out of scope; the two native cases of
  `test_recovery.py` are in scope only through their per-read timeout.
- No re-run of the GitHub verdict and no change to release 8.0.7, its tag or its
  assets.

## Decisions

### D1: one liveness bound, asserted by every row

`tests/serving/handoff/fixtures.py`, which relay, native and serving tests
already import, declares `LIVENESS_SECONDS = 2.0` with the rule it carries. Each
row above asserts `elapsed < LIVENESS_SECONDS`. Two seconds leaves every
budget at least 1.0 s of headroom and the first five rows 1.5 s or more, while
an honest run of each test still takes its sub-second budget, so the suite does
not slow down. One constant is the single source of the number and its
meaning; a different number in one test is then visible as a departure.

Alternatives: a per-test multiple of the budget keeps nine numbers that have to
be reasoned about one by one; pytest-timeout would add a dependency and turns a
hang into a test error, not a statement about the product.

### D2: what refuses the wrong path when the bound is only liveness

A liveness bound is enough only where something else separates the honest path
from the one the test refuses. For each row:

- Slow framing (both files): an exchange that renewed its budget on progress
  would outlast the 1.28 s trickle and return 200 with the upstream's body, so
  the `504` status, `upstream_deadline_exceeded` or `catalog_deadline_exceeded`
  code and the exact output refuse it.
- Stalled envelope: a reader without its own bound waits for the controller to
  end the body after 3 s and reports `400 incomplete handoff request`; the
  asserted `408` refuses it.
- Stalled reader, stalled lookup, reused connection: the refused path holds the
  admission slot past `wait_until`'s 4 s, or waits out the 10 s lookup, or waits
  out the upstream's 10 s stall of the second request, each longer than the
  bound.
- Stalled TLS: the armed-budget assertion of `stalled-tls-expiry-assertion`.
- Frozen exchange (native): the refused path is one that a per-read timeout
  ends instead of the exchange budget. The per-read timeout becomes
  `2 * LIVENESS_SECONDS`, so that path returns no sooner than 4 s and the bound
  refuses it with 2 s to spare; the upstream holds for 5 s and the client waits
  5 s, so both still outlast it. Slow framing there is refused by its status.
- Stalled native writer (catalog): nothing but the bound separated them; an
  exchange that armed its writes with the connection's own 0.3 s timeout returns
  the same status and closes the same connection. See D3.

### D3: record the armed write timeouts of the stalled native writer

The test hands the product a thin wrapper around the downstream socket that
records each `settimeout` value and delegates everything else. It asserts that
every write is armed with a positive timeout of at most the 0.04 s catalog
budget and that the last call restores the original 0.3 s. A product that arms
a write with the original timeout, or with any fixed value above the budget,
fails the recorded assertion whatever the runner's speed. The wrapper is local
to the test, the only one that needs it.

## Risks / Trade-offs

- R1: two seconds is not a proof against every runner. A pause longer than
  1.5 s would still fail an honest run; the hosted Windows handshake of
  `7fcde334` is the one observation of that size, and Windows is leaving the
  supported platforms.
- R2: a product that ends an exchange late but before the refused path, for
  example at twice its budget, now passes rows whose only separation was the
  tight bound. Budget arithmetic stays covered deterministically by the
  stepped and frozen clock tests (`test_verified_tls_cannot_refund_time_spent_connecting`,
  the stalled-TLS armed budget, the catalog late-header verdict) and, for
  downstream writes, by D3.
- R3: the native frozen-exchange cases need a native executable. They are run
  locally against the released 8.0.7 executable, whose relay code `dev` has not
  changed, and on the pull request's native release jobs, which build a fresh
  one; no mutation of the native product is run locally.

## Migration

None. The tests run as before; no command or configuration changes.
