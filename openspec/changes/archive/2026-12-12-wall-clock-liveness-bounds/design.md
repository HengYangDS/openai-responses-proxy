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
1.8 s. The first five rows have less than one second. Two rows already read
`2.0` and change name only: the stalled reader, and the stalled TLS row, whose
`elapsed` came from the clock that test patches and so could never fail; it is
now read from `time.perf_counter()`.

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

- Slow framing (both files): an exchange whose budget does not expire lets the
  1.28 s trickle finish. The transport test then answers `503`, because the
  trickled `{}` is no valid Responses result (`invalid_terminal_json`), or, for
  the committed stream, relays an extra `2\r\n{}\r\n`; the catalog test
  answers `200` or `403` with the upstream's body. The asserted `504`, its
  `upstream_deadline_exceeded` or `catalog_deadline_exceeded` code and the exact
  output refuse each.
- Stalled envelope: a reader without its own bound waits for the controller to
  end the body after 3 s and reports `400 incomplete handoff request`; the
  asserted `408` refuses it.
- Stalled reader, stalled lookup: the refused path holds the admission slot past
  `wait_until`'s 4 s, or waits out the 10 s lookup, each longer than the bound.
- Reused connection: a pooled connection that kept the first request's deadline
  instead of taking the new one (`renew`) raises the same
  `ExchangeDeadlineError` the test expects, about 5 s later. Only the bound
  refuses it, by about 3 s.
- Stalled TLS: the armed-budget assertion of `stalled-tls-expiry-assertion`.
- Frozen exchange (native): the refused path is one that a per-read timeout
  ends instead of the exchange budget. The per-read timeout becomes
  `2 * LIVENESS_SECONDS`, so that path returns no sooner than 4 s and the bound
  refuses it with 2 s to spare; the upstream holds for 5 s and the client waits
  5 s, so both still outlast it. Slow framing there is refused by its status.
  This holds while `2 * LIVENESS_SECONDS` stays below those two 5 s values; a
  larger constant needs them raised with it.
- Stalled native writer (catalog): nothing but the bound separated them; an
  exchange that armed its writes with the connection's own 0.3 s timeout returns
  the same status and closes the same connection. See D3.

### D3: record the timeout the stalled write is armed with

The test replaces the handler's `wfile` with a thin wrapper that records
`connection.gettimeout()` at each `write` and delegates everything else, and it
runs the exchange on a stepped clock: `time.monotonic` moves only when the
upstream read spends 0.01 s of the 0.04 s budget. The peer reads nothing, so
the first chunk's write is the one that stalls, and the test asserts
`write_timeouts == [pytest.approx(0.03)]` — the budget left after the read —
and that the connection is back at its own 0.3 s when the exchange ends. A
product that arms the write with the original 0.3 s, or with a fresh 0.04 s
budget, fails that assertion whatever the runner's speed. The armed timeout
still blocks in real time, so liveness is read from `time.perf_counter()`.

The record is taken at the write, not at `settimeout`: an armed value that no
write follows, such as the one before the headers that `MemoryHandler` never
writes, is not observed. A write made through another method than `write` would
bypass it; the product writes only through `write`. The wrapper is local to
the test, the only one that needs it.

## Risks / Trade-offs

- R1: two seconds is not a proof against every runner. A pause longer than a
  row's headroom still fails an honest run: 1.0 s for the stalled reader, whose
  bound was already 2.0 s, and 1.5 s or more for every other row. The hosted
  Windows handshake of `7fcde334` is the one observation of that size, and
  Windows is no longer a supported platform.
- R2: a product that ends an exchange late but before the refused path, for
  example at twice its budget, now passes rows whose only separation was the
  tight bound. Budget arithmetic stays covered deterministically by the
  stepped and frozen clock tests (`test_verified_tls_cannot_refund_time_spent_connecting`,
  the stalled-TLS armed budget, the catalog late-header verdict) and, for
  downstream writes, by D3's exact remaining budget. The reused-connection row
  is the one whose wrong path only the bound refuses (D2).
- R3: the native frozen-exchange cases need a native executable. They are run
  locally against the released 8.0.7 executable, whose relay code `dev` has not
  changed, and on the pull request's native release jobs, which build a fresh
  one; no mutation of the native product is run locally.

## Migration

None. The tests run as before; no command or configuration changes.

## Review

An independent review of `8a79adf0` by a fresh session found nothing that
blocks the Change on correctness. Its findings and their answers:

1. The records described D3 as recording every `settimeout` and checking the
   last call; the code records the timeout at each write and checks the final
   state. Answered in this design (D3), in task 1.3 and in the proposal.
2. `0 < armed <= 0.04` could not tell the remaining budget from a fresh 0.04 s.
   Answered in code (`b64a4854`): the test steps the clock and asserts
   `write_timeouts == [pytest.approx(0.03)]`; a write armed with the original
   timeout records `[0.3]` and one armed with a fresh budget records `[0.04]`,
   and both fail (task 2.2).
3. The honest stalled-writer path still had a 0.04 s real-time window in which a
   slow runner would expire the budget before the first write. Answered by the
   same change: the exchange's clock moves only when the test steps it, so the
   window is gone and the 0.04 s budget stays.
4. The stalled-TLS `elapsed` came from the patched clock and could never fail.
   Answered in code: it is read from `time.perf_counter()`, and the Context
   says so.
5. The records were wrong in five smaller places, each answered in place: the
   reused-connection row of D2 (only the bound refuses it); R1 (the stalled
   reader has 1.0 s, not 1.5 s); the constant's comment, which now uses the
   proposal's wording; task 2.1, which said `[502]` where the run recorded
   `[503]` and missed that the stream phase fails on its output; and the missing
   evidence names and a local time labelled `Z` in tasks 1.4, 2.2–2.4 and 3.1.
   The hand-written stamps were the cause: the logs now carry the UTC time they
   were written, read from the file system.
6. An uncommitted proposal edit miscounted the rows. It was rewritten before
   commit: all nine rows assert the constant.

The review also confirmed the account of task 2.1's planned mutation site, the
`wfile` delegation, the native cases and the untouched reconnect case, and
noted the dependency of the native case on its two 5 s values, now stated in
D2.
