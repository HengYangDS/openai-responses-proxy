# Tasks

## 1. Canonical payload member paths

- [ ] 1.1 Add a test in `tests/lifecycle/test_integrity.py` that `candidate.validate` and `artifact._archive_blobs` reject a member path with a `..`, `.`, empty or absolute segment. Done when it fails against the current `is_runtime_file`.
- [ ] 1.2 Make `inventory.is_runtime_file` accept only canonical `bin/` member paths (D1). Done when 1.1 and the existing lifecycle tests pass.

## 2. Watchdog single live listener child

- [ ] 2.1 Add a test in `tests/lifecycle/supervision/test_watchdog.py` that a second spawn over a child still running terminates the earlier child first. Done when it fails against the current loop.
- [ ] 2.2 Terminate a retained live child before spawning a new one (D2). Done when 2.1 and the existing watchdog tests pass.

## 3. CR-only SSE event boundary

- [ ] 3.1 Add a test in `tests/relay/sse/test_framing.py` that a stream separated by `\r\r` yields events instead of hitting the buffer limit. Done when it fails against the current `_pop_event`.
- [ ] 3.2 Add `b"\r\r"` to the separator tuple in `_pop_event` (D3). Done when 3.1 and the SSE tests pass.

## 4. Remove `Exchange.is_responses`

- [ ] 4.1 Delete the field, the constructor argument and the `False` sides of its conditions (D4). Done when a whole-tree search finds no `is_responses` on `Exchange` and the relay tests pass.

## 5. Redundant exception subclasses

- [ ] 5.1 Simplify `_request` to `except TypeError, ValueError:` (D5). Done when the recovery tests pass.

## 6. Handoff control zero-length body status

- [ ] 6.1 Change the zero/missing-length case in `prepare_handoff` to 400 and update the case in `tests/serving/handoff/test_control.py` (D6). Done when the control tests pass.

## 7. Stale ignored test caches

- [ ] 7.1 Remove `tests/providers/__pycache__` and `tests/reliability/__pycache__` and their empty parents (D7). Done when neither directory exists.
