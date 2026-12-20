# Design

## Context

`responses.relay` logs `responses_admitted` before the upstream exchange and `responses_released`
in its `finally` block after the downstream response has been written (`relay/responses.py`).
The loopback client returns from reading the response before that `finally` statement runs.

`tests/relay/fixtures.py::running_proxy` wraps a `ThreadingHTTPServer` whose handler threads are
non-daemon; its cleanup joins them only when the context exits, and the temporary log directory is
removed at the same moment. A test that must assert the complete event set therefore has to read
the log inside the context, after the handler has logged its release.

## Goals / Non-Goals

- Goal: the event-set assertion is deterministic and names the complete set including
  `responses_released`.
- Non-goal: changing the relay's logging order or `running_proxy`'s cleanup semantics.

## Decisions

### D1 — Wait for the release event with a bounded deadline

A module helper `_await_released_log(timeout: float = 5.0) -> str` reads the operational log
until it contains `event=responses_released`, polling at 10 ms intervals and raising
`AssertionError("response handler did not log its release")` if the deadline passes. The test
calls it in place of the immediate read and includes `responses_released` in the sorted event
set. The other test in the file that reads the log for absence assertions keeps its immediate
read; its assertions do not depend on the release event.

## Risks / Trade-offs

- The helper adds a fixed 10 ms poll interval and a 5 s bound; the release normally appears within
  a few milliseconds, so the wait is negligible and a missing release fails loudly rather than
  passing on a short log.
- A product regression that stops logging `responses_released` now fails this test after 5 s
  instead of failing immediately; the failure message names the missing release.
