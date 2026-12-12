# Proposal

## Why

On 2026-12-12 the GitHub dev push of `761354e7` (run 48918968835) failed a test
that bounded a 0.4 s exchange by `elapsed < 0.55` and measured 0.672 s on a
loaded hosted runner. The Change `stalled-tls-expiry-assertion` fixed that one
test: it asserts the armed budget deterministically and keeps the wall clock
only as a liveness bound, `elapsed < 2.0`.

Other tests have the same shape, a sub-second product budget bounded by a
wall-clock assertion with less than one second of headroom. Each can fail a
hosted verdict the same way, and a verdict is never rerun
(`docs/operations/forge-operations.md`). The tightest is the stalled catalog
writer: a 0.04 s budget bounded at 0.2 s, 0.16 s of headroom.

## What Changes

- `tests/serving/handoff/fixtures.py` gains `LIVENESS_SECONDS = 2.0`, the one
  wall-clock bound these tests assert, with the rule it carries: a test's
  wall-clock bound says only that a bounded operation returned; the budget
  itself is asserted by status, error code or armed timeout, and the path the
  test refuses either fails those assertions or takes longer than the bound.
- Every test whose wall-clock bound guards a sub-second budget asserts
  `LIVENESS_SECONDS` instead of its own number:
  `tests/relay/test_transport_deadline.py` (the stalled-TLS bound and the
  slow-framing bound), `tests/relay/test_catalog_deadline.py` (the stalled
  writer and slow framing), `tests/relay/test_downstream_deadline.py`,
  `tests/relay/test_transport_resolution.py`,
  `tests/relay/test_connection_reuse.py`,
  `tests/serving/handoff/test_control.py` and
  `tests/relay/native/test_recovery.py` (the frozen-exchange cases). All nine
  rows of the design's Context table assert the constant; the stalled reader
  and the stalled TLS rows already read `2.0` and change name only, and the
  stalled TLS row now reads its elapsed time from an unpatched clock. The native
  file's `test_frozen_reconnect_header_acquisition_obeys_stream_deadline` keeps
  `elapsed < 3`: its budget is 2.0 s, so its bound is not the kind this Change
  removes.
- The stalled catalog writer, whose only discriminating assertion was its
  wall-clock bound, runs on a stepped clock, records the timeout the connection
  carries when the product writes, and asserts that the stalled write is armed
  with exactly the budget left after the upstream read, 0.03 s of 0.04 s, and
  that the connection's own timeout is back when the exchange ends.
- The native frozen-exchange cases raise their per-read timeout from 2.0 s to
  twice `LIVENESS_SECONDS`, so an exchange that a read timeout rather than the
  exchange budget ends cannot return inside the bound.
- No product behavior changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a test-only correction.

## Impact

Tests and this Change's record only. No source, dependency, command, workflow,
release asset or published artifact changes. Bounds that guard a budget of two
seconds or more (`tests/relay/native/test_recovery.py`'s reconnect case,
`tests/serving/handoff/subprocess/test_transition.py`) and the performance
measurements under `tests/performance/` keep their own numbers.
