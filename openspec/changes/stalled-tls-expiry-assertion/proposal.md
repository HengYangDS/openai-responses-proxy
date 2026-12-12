# Proposal

## Why

The GitHub dev push of the archived close head `761354e7` (run 48918968835)
failed one test. `test_stalled_tls_handshake_closes_within_the_remaining_wall_clock_budget`
asserted `elapsed < 0.55` and measured 0.672 s on a loaded hosted macOS runner
(`tests/relay/test_transport_deadline.py:379`); the 504 status and
`upstream_deadline_exceeded` code assertions before it passed, and the exchange
released its connection. A job a runner took is a verdict
(`docs/operations/forge-operations.md`), so the failure stopped the dev push's
`Admission` and the close could not publish `main`; it is not a rerun.

The bound measures the runner's timer wakeup latency as much as the product's
expiry. The product arms each blocking operation with the remaining budget —
`tests/relay/test_transport_deadline.py::test_verified_tls_cannot_refund_time_spent_connecting`
proves that deterministically with a frozen clock and an asserted armed
timeout — and `7fcde334` records the same class of hosted-runner failure for
the sibling verified-TLS case.

## What Changes

- `tests/relay/test_transport_deadline.py`: the stalled-TLS test records the
  timeout armed on the handshake socket and asserts it is the remaining budget
  (`0 < budget <= 0.2` for a 0.4 s budget after 0.25 s of connect), which
  catches a renewed budget deterministically; the wall-clock assertion keeps
  only the liveness claim, that the exchange returns before the server's 3 s
  hold, at `elapsed < 2.0` instead of `elapsed < 0.55`.
- No product behavior changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a test-only correction.

## Impact

Only the one test and this Change's record. No source, dependency, command,
workflow, release asset, or published artifact changes; the 8.0.7 release and
its tag stay as published.
