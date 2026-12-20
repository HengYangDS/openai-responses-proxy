# Proposal

## Why

`tests/relay/test_input_recovery.py::TestInputRecovery::test_recovery_transport_failure_is_terminal_without_normal_retry`
reads the operational log while the `running_proxy` context is still yielded, so the server
handler thread that writes the request may still be running. The relay handler logs
`responses_released` in its `finally` block after the response bytes reach the client. The test's
complete event-set assertion therefore races that write: the read either sees
`responses_released` or misses it depending on thread scheduling.

On 2026-12-19 and 2026-12-20 the same commit failed three of five full proof and hosted CI runs
only on this assertion (`extra 'responses_released'`), and passed on every rerun.

## What Changes

- The test waits for the handler's `responses_released` event with a bounded deadline before it
  reads the operational log, and includes `responses_released` in the expected event set.
- The close refresh applies the supply moves due on 2026-12-20 — cyclopts 5.8.1, filelock 4.7.0,
  the `python:3.14.11-bookworm` digest and `uv.lock` python-discovery 1.9.15 — and records a new
  supply reading, because a Change created on a later day requires a reading no earlier than the
  Change's creation day.

No product code changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The relay's event contract is unchanged; the test now waits for the complete log.

## Impact

- Tests: `tests/relay/test_input_recovery.py`.
- Supply: `pyproject.toml`, `uv.lock`, `.config/ci/graph/toolchains.cue`,
  `.config/ci/linux-release-image`, `docs/evidence/supply-reading.json`.
- No change to the CLI surface, wire protocol, storage layout or loopback boundary.
