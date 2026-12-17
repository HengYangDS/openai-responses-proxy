# Proposal

## Why

The whole-repository audit of 2026-12-17 found seven defects that no test or gate
covers today. Two of them let state escape its owner: a signed release manifest
whose paths contain `..` is accepted by the payload admission checks, and the
resident watchdog can spawn a second listener while an earlier child is alive but
not yet listening. One lets a stream stall: the SSE parser recognises only LF and
CRLF blank lines, so a CR-only upstream accumulates the prelude until the buffer
limit fails the stream. The other four are smaller: a field on `Exchange` that is
always true, an exception list naming `ValueError` subclasses, a handoff control
refusal that answers 413 to an empty body, and ignored test caches from a removed
test tree.

## What Changes

- A payload path is admitted only when it is a canonical relative path under
  `bin/`. `inventory.is_runtime_file` and `owned_files.canonical_relative` refuse
  any member with `.`, `..`, an empty segment, a backslash, a leading `/` or a
  Windows drive; the candidate check, archive inventory check, manifest validation
  and serving-digest check apply that one predicate.
- The watchdog terminates any retained listener child that is still running before
  it spawns a new one, so at most one listener child is alive at a time.
- The SSE event parser recognises a blank line made of `\r` alone as an event
  boundary in addition to `\n\n` and `\r\n\r\n`.
- `Exchange.is_responses` is deleted; every `Exchange` is a Responses exchange and
  the recovery paths it gated are unconditional.
- `protocol/recovery/execution._request` catches only `TypeError, ValueError`.
- The handoff control endpoint answers HTTP 400 to a zero or missing
  `Content-Length`, and HTTP 413 only to a body over the control limit.
- The ignored `__pycache__` directories left under `tests/providers/` and
  `tests/reliability/` are removed from the working tree.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-upgrade`: payload admission accepts only canonical runtime member paths;
  the watchdog keeps at most one live listener child; a handoff control request
  with no declared body length is a 400 refusal.
- `provider-portable-responses`: an SSE event ends at any of the three standard
  blank-line forms, including a lone `\r`.

## Impact

- Product code under `serving/inventory.py`, `lifecycle/candidate.py`,
  `lifecycle/artifact.py`, `lifecycle/projection.py`, `lifecycle/supervision/watchdog.py`,
  `relay/sse.py`, `relay/exchange.py`, `relay/responses.py`,
  `protocol/recovery/execution.py` and `serving/control.py`, with tests under
  `tests/lifecycle/`, `tests/relay/` and `tests/serving/`.
- No public CLI, error code, counter or wire format changes. A malformed handoff
  control envelope now receives 400 instead of 413 for a zero length.
- A release Change ships this in the next patch release after this Change lands.
