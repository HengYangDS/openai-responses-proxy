# Design

## Context

An exchange has one deadline: `Exchange.deadline = time.monotonic() + UPSTREAM_TIMEOUT`
(`src/openai_responses_proxy/relay/exchange.py`), and every blocking operation it makes spends what is left of it.
`_connect` (`src/openai_responses_proxy/relay/upstream.py:152`) arms the socket with
`min(timeout, _remaining(deadline))` before `sock.connect`, then re-arms it with
`min(timeout, _remaining(deadline))` for the TLS handshake (line 172). The timeout the handshake actually runs under
is therefore the remaining budget, not the exchange's original timeout.

`test_stalled_tls_handshake_closes_within_the_remaining_wall_clock_budget`
(`tests/relay/test_transport_deadline.py`) starts a listener that accepts and holds the handshake for up to 3 s,
spends 0.25 s inside `socket.socket.connect` after the real connect, sets `UPSTREAM_TIMEOUT` to 0.4, and asserts that
the exchange returns 504 with `upstream_deadline_exceeded` within a wall-clock bound.

| Fact                                   | Value                                                                   | How it was read                                                         |
| -------------------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Designed wall clock                    | 0.25 s of connect plus at most 0.15 s of handshake                      | the patched connect and the arming at `upstream.py:172`                 |
| Hosted measurement                     | 0.672 s against a 0.55 s bound                                          | GitHub run 48918968835, job 150453139809, the test's line 379           |
| Armed handshake budget by construction | at most 0.15 s of the 0.4 s timeout                                     | `min(timeout, _remaining(deadline))` after the 0.25 s connect           |
| Sibling deterministic proof            | 26.8 s recorded at `wrap_socket` of a 30 s timeout after 3.2 s of connect | `test_verified_tls_cannot_refund_time_spent_connecting`                |

The sibling test records `sock.gettimeout()` inside a patched `wrap_socket` and asserts the armed value, so the
product's budget arithmetic is already proven without wall clock. `7fcde334` records the same hosted-runner class of
failure for that sibling and keeps this test's short wall-clock expiry.

## Goals / Non-Goals

**Goals:**

- The stalled-TLS test fails deterministically when the handshake is armed with more than the remaining budget, and
  passes whatever the runner's timer wakeup latency is.
- Its wall-clock assertion keeps one meaning: the exchange returns before the peer's 3 s hold, not within a fixed
  number of timer wakeups.

**Non-Goals:**

- No product change: the deadline arithmetic, the retry policy and the sibling deterministic test stay as they are.
- No re-run of the GitHub verdict and no change to release 8.0.7, its tag or its assets.

## Decisions

**D1 — The armed budget observed at `wrap_socket` is the semantic assertion.** The test patches
`upstream_exchange._TLS_CONTEXT` with a real `ssl.create_default_context()` whose `wrap_socket` records
`sock.gettimeout()` and delegates to the original, as the sibling test does. The patch sits inside the real connect
path, so the recorded number is the timeout the handshake runs under. The assertion is `0 < budget <= 0.2`: by
construction the remaining budget is at most 0.15 s, while a budget renewed with the full timeout would be 0.4 s.

**D2 — The wall-clock assertion bounds liveness only, at `elapsed < 2.0`.** The designed wall clock is 0.40 s; the
hosted failure measured 0.672 s, 0.27 s above it. The new bound keeps 1.33 s of slack above the observed value and
1.0 s below the peer's 3 s hold, so a hung or retried exchange still fails the test while timer latency cannot.
Cases considered: leaving 0.55 fails the observed runner; replacing the wall clock with the armed budget alone would
stop detecting an exchange that returns only after the hold; freezing `time.monotonic` would stop measuring liveness
and duplicates what the sibling already proves.

**D3 — The failure classification this rests on.** An `elapsed` of 0.672 s can mean the handshake was armed with the
full 0.4 s (a defect), that the remaining 0.15 s expired and the process was scheduled 0.27 s late, or that the
exchange was retried past its deadline. D1 separates the first case from the other two at the point of arming; the
504 with `upstream_deadline_exceeded` shows the deadline path raised rather than a completed exchange; and the retry
loop checks `_remaining` before each attempt, so a retry cannot extend the exchange without raising. The sibling
test, the full proof and the GitLab macOS job all ran the same arming code and passed, so the latency case is the
one that remains, and it is a runner property, which D2 bounds.

## Risks / Trade-offs

**R1 — A slow runner costs the armed-budget assertion nothing, but an extremely loaded one could exceed 2.0 s.** That
is over ten times the observed latency; ten repeats at nice 15 measure it locally, and a failure there would be a
genuine environment limit rather than a product defect.

**R2 — The test still runs a real handshake against a silent peer, so its wall clock includes one real timeout.** That
is intended: it is what the liveness bound measures.

There is no migration, no runtime surface and no external state; the change cannot roll back anything and needs none.
