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
`AssertionError("response handler did not log its release")` if the deadline passes. A log file
missing at a poll instant counts as "not yet", so a rotation or first write cannot escape the
bounded wait as `FileNotFoundError`. The test calls the helper in place of the immediate read and
includes `responses_released` in the sorted event set. The other test in the file that reads the
log for absence assertions keeps its immediate read; its assertions do not depend on the release
event.

The helper returns on the first poll that contains the event, which relies on
`responses_released` being the handler's final log line; `tests/relay/test_response_endings.py`
pins that order, and a regression that logs another event after the release would surface there.

### D2 — Apply the supply moves the close refresh owes

The repository reading at 2026-12-19 predates this Change, so `supply.gaps` reports
`supply_reading_predates`. The close refresh applies the moves the reader reports due —
cyclopts 5.8.1 and filelock 4.7.0 in `pyproject.toml` and `uv.lock`, the same-tag
`python:3.14.11-bookworm` digest in `.config/ci/graph/toolchains.cue` and
`.config/ci/linux-release-image`, and `uv.lock` python-discovery 1.9.15 — then records the reading
with `mise run supply:write`. Held host-managed pins are left unchanged.

## Risks / Trade-offs

- The helper adds a fixed 10 ms poll interval and a 5 s bound; the release normally appears within
  a few milliseconds, so the wait is negligible and a missing release fails loudly rather than
  passing on a short log.
- A product regression that stops logging `responses_released` now fails this test after 5 s
  instead of failing immediately; the failure message names the missing release.
- The supply refresh is carried by this Change because it must land before `mise run quick`
  accepts the Change; it changes dependency patch/minor pins only, within the declared release
  age.

## Review outcome

An independent reviewer, given only `git diff a41402fe 3ad0bf5f` and an extracted copy, approved
the change with no blocking or important finding and three minor notes. Two were applied: the
helper now counts a missing log file as "not yet", and the supply-reading wording in the proposal
matches what `supply.gaps` enforces. The third — the final-line assumption above — is recorded in
D1 rather than changed.
