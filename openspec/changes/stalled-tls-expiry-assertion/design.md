# Design

## Context

An exchange has one deadline: `Exchange.deadline = time.monotonic() + UPSTREAM_TIMEOUT`
(`src/openai_responses_proxy/relay/exchange.py`), and every blocking operation it makes spends what is left of it.
`_connect` (`src/openai_responses_proxy/relay/upstream.py:152`) arms the socket with
`min(timeout, _remaining(deadline))` before `sock.connect`, then re-arms it with
`min(timeout, _remaining(deadline))` for the TLS handshake (line 172). The timeout the handshake actually runs under
is therefore the remaining budget, not the exchange's original timeout.

`test_stalled_tls_handshake_arms_only_the_remaining_budget`
(`tests/relay/test_transport_deadline.py`) starts a listener that accepts the connection and holds the handshake
for up to 3 s, advances the patched clock by 0.25 s inside `socket.socket.connect` after the real connect, sets
`UPSTREAM_TIMEOUT` to 0.4, and asserts that the exchange returns 504 with `upstream_deadline_exceeded`, that the
handshake was armed with the remaining 0.15 s, and that the call returns within a liveness bound.

| Fact                                   | Value                                                          | How it was read                                         |
| -------------------------------------- | -------------------------------------------------------------- | ------------------------------------------------------- |
| Designed wall clock                    | 0.25 s of accounted connect plus at most 0.15 s of handshake   | the stepped connect and the arming at `upstream.py:172` |
| Hosted measurement                     | 0.672 s against a 0.55 s bound                                 | GitHub run 48918968835, job 150453139809                |
| Armed handshake budget by construction | exactly 0.15 s of the 0.4 s timeout                            | `min(0.4, 0.4 − 0.25)` after the stepped connect        |
| Local call duration                    | 0.16–0.17 s in ten consecutive runs                            | `--durations` in the kept repeat logs                   |
| Sibling deterministic proof            | 26.8 s recorded at `wrap_socket` of a 30 s timeout after 3.2 s | `test_verified_tls_cannot_refund_time_spent_connecting` |

The sibling test records `sock.gettimeout()` inside a patched `wrap_socket` and asserts the armed value, so the
product's budget arithmetic is already proven without wall clock. `7fcde334` records the same hosted-runner class of
failure for that sibling and keeps this test's short wall-clock expiry.

## Goals / Non-Goals

**Goals:**

- The stalled-TLS test fails deterministically when the handshake is armed with more than the remaining budget, and
  passes whatever the runner's timer wakeup latency is, because the test spends no real time before the arming.
- Its wall-clock assertion keeps one meaning: the exchange returns before the peer's 3 s hold ends the handshake, not
  within a fixed number of timer wakeups.

**Non-Goals:**

- No product change: the deadline arithmetic, the retry policy and the sibling deterministic test stay as they are.
- No re-run of the GitHub verdict and no change to release 8.0.7, its tag or its assets.

## Decisions

**D1 — The armed budget observed at `wrap_socket` is the semantic assertion.** The test patches
`upstream_exchange._TLS_CONTEXT` with `ssl.create_default_context(cafile=certifi.where())`, the same context
`_upstream_tls_context()` builds for production, and its `wrap_socket` records `sock.gettimeout()` before delegating,
as the sibling test does. The patch sits inside the real connect path, so the recorded number is the timeout the
handshake runs under. The connect phase advances the patched `time.monotonic` by exactly 0.25 s and spends no real
time, so the re-arming computes `min(0.4, 0.4 − 0.25) = 0.15` exactly, and the assertion is
`len(tls_budgets) == 1 and tls_budgets[0] == pytest.approx(0.15, abs=0.01)`. The tolerance is float slack, not a
range: an assertion such as `0 < budget <= 0.2` would accept a budget of 0.001 s, which a correct arming cannot
produce.

Why the sibling's frozen clock is not reused: the sibling never needs the exchange to expire — its handshake
completes and it asserts 200 — so it freezes `time.monotonic` and the deadline never passes. Here the exchange must
expire and return 504, and the expiry it must observe is the deadline arithmetic of `Exchange.pause`, which reads the
clock; a frozen clock would leave that path untested. So the clock stays live and only the connect phase is stepped.
Every real wait left in the test is the 0.15 s socket timeout of the silent handshake, which is the thing the test
intends to measure.

**D2 — The wall-clock assertion bounds liveness only, at `elapsed < 2.0`.** Measured here, the call takes 0.17 s
(`--durations=1`, ten repeats 0.16–0.17 s). The 2.0 bound is about 12× that call, about 5× the 0.40 s the design
allows (0.25 + 0.15), and about 3× the 0.672 s the hosted runner measured. It does not detect a bounded extra cost:
an exchange that spends, say, 1.0 s more than designed still passes. That split is intended: D1 decides whether the
budget is right, and D2 decides only whether the exchange returned at all — the peer holds the connection for up to
3 s and then closes it, so a path that waits for the peer instead of timing out returns after the hold and past
2.0 s. The test has no in-test hang bound of its own: the repository configures no `pytest-timeout`, and a hang
outside the handshake would be stopped by the run's job limit, not by this assertion. Cases considered: keeping 0.55
fails the observed runner; replacing the wall clock with the budget alone stops detecting a return after the hold;
freezing `time.monotonic` throughout stops the exchange from expiring.

**D3 — The failure classes an over-long `elapsed` can belong to, and which assertion separates each.** The complete
list of ways the exchange can take longer than the 0.40 s design:

1. **The handshake is armed with the full timeout (0.4 s) instead of the remaining budget.** A defect in the
   re-arming, and only the budget assertion separates it: the 504 and `upstream_deadline_exceeded` still appear,
   because a 0.25 s connect plus a 0.4 s handshake timeout already passes the 0.4 s deadline and the retry raises on
   `Exchange.pause`. The sabotage run of 1.3 shows exactly this: the 504 and code assertions passed and the run failed
   at `AssertionError: handshake armed with [0.4] of a 0.4s exchange`.
2. **The exchange is retried past its deadline.** `Exchange.pause` raises `ExchangeDeadlineError` when the delay would
   cross the deadline, and `_remaining` is checked before each attempt, so a retry cannot extend the exchange without
   raising; a second connect would also record a second budget, which `len(tls_budgets) == 1` refuses.
3. **The connect phase itself spends extra real time before the handshake is armed.** Removed by construction: the
   0.25 s is a clock step, not a sleep, and the only real work in the phase is the loopback `connect`, so the armed
   budget cannot depend on how the runner schedules the process between `connect` and the re-arming.
4. **The process is scheduled late during the real 0.15 s handshake timeout, or elsewhere in the exchange.** This is
   the hosted failure: the budget was correct, the expiry was correct, and timer wakeup latency added 0.27 s. D1 is
   blind to it by design, and D2 bounds it at 2.0 s.

The 504 and `upstream_deadline_exceeded` still show that the deadline path raised rather than a completed exchange
returning, but they do not separate class 1, which is why the budget assertion exists.

## Risks / Trade-offs

**R1 — A heavily loaded runner can still exceed 2.0 s.** That is about 12× the 0.17 s local call and about 5× the
0.40 s design, so the margin is bounded but finite; ten consecutive runs at nice 15 took 0.16–0.17 s each. A failure
there is an environment limit rather than a product defect, and its message records the measured `elapsed`.

**R2 — The test still runs a real 0.15 s socket timeout against a silent peer.** That is intended: the real wait is
the liveness signal D2 reads.

## Migration

There is no migration, no runtime surface and no external state; the change cannot roll back anything and needs none.

## Review

One independent review by a fresh session that had not seen the change, 2026-12-12.

**Important 1 — the armed-budget assertion still depended on real time before the arming.** Correct. The first
version slept 0.25 s in the patched connect; a sleep that overshoots by more than 0.15 s arms the handshake after the
deadline has already passed, and the assertion then fails for a reason unrelated to the product. The test now
advances the patched clock and sleeps nothing (D1), which removes the pre-arming real time, and D3 records why the
sibling's frozen clock cannot be reused.

**Important 2 — the case list was incomplete and one claim in it was wrong.** Correct. D3 now lists all four
classes, includes the connect-phase cost, and states that a full-timeout arming yields the same 504 and
`upstream_deadline_exceeded`, which the sabotage log proves.

**Minor — a range assertion accepts a wrong small budget.** Fixed: the assertion is `pytest.approx(0.15, abs=0.01)`
(D1).

**Minor — `elapsed < 2.0` is not a hang bound.** Accepted and stated in D2: the only in-test backstop is the peer's
3 s close, and the repository configures no `pytest-timeout`.

**Minor — 2.0 no longer detects a bounded extra cost.** Accepted as intended: that is what D2 means.

**Minor — the task evidence quoted a value its log does not contain, and put execution output in `tasks.md`.**
Fixed: `tasks.md` quotes only values the kept logs contain and cites them by path.

**Minor — "over ten times the observed latency" was wrong and unmeasured.** Fixed in R1 with the measured call time
and the ratios that follow from the named figures.

**Minor — "the GitLab macOS job" was unnamed.** Removed; the design rests on the sibling test and the release proof.

**Nit — the test name still said `wall_clock_budget`.** Renamed to
`test_stalled_tls_handshake_arms_only_the_remaining_budget`.

**Nit — a bare `ssl.create_default_context()` differs from production.** Fixed: the patched context is built with
`certifi.where()`, as `_upstream_tls_context()` does.

**Nit — the migration sentence had no heading.** Added.
