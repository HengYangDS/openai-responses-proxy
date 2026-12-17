# Design

## Context

- `serving/inventory.is_runtime_file` returns `relative.startswith("bin/")`. Its
  callers validate signed release inventories and serving digests. `candidate.write_projection`
  joins `PurePosixPath(blob.path).parts` onto the install root and passes the target to
  `owned_files.write_bytes`, whose `_real_parent` walks the relative parts without rejecting
  `..`. A manifest member named `bin/../x` passes every check.
- `lifecycle/supervision/watchdog.run` reaps exited children with `_reap_children`, then,
  when `is_proxy_up()` is false, spawns a new listener without checking whether a retained
  child is still running. A listener that is slow to start stays alive across more than one
  `CHECK_INTERVAL` (15 s) and receives another sibling on each interval up to `MAX_BACKOFF`.
- `relay/sse._pop_event` looks for `b"\n\n"` and `b"\r\n\r\n"` only. The event-stream
  standard also allows a blank line of `b"\r\r"`. A CR-only upstream therefore never yields an
  event and the buffer reaches `SSE_BUFFER_MAX_BYTES`.
- `relay/exchange.Exchange` is constructed in one place, `relay/responses.py`, after
  `is_responses` is known true; the catalog route never constructs an `Exchange`. Every
  `is_responses` condition has only one reachable answer.
- `protocol/recovery/execution._request` catches `TypeError, ValueError, json.JSONDecodeError,
UnicodeDecodeError`; the last two are `ValueError` subclasses.
- `serving/control.prepare_handoff` maps `content_length <= 0` to the same 413 refusal as a
  body over the control limit.
- `tests/providers/__pycache__` and `tests/reliability/__pycache__` hold `.pyc` files whose
  source modules no longer exist in the tree.

## Goals / Non-Goals

**Goals:** every admitted payload path is canonical and stays inside its root; the watchdog
never holds more than one live listener child; every standard SSE blank-line form ends an
event; dead branches and redundant conditions leave the touched code; tests pin each fix.

**Non-Goals:** no change to the SSE wire format written downstream, no change to retry counts,
error codes, counters or CLI output; no change to how the watchdog decides whether a listener
is needed; no new dependency.

## Decisions

### D1. One canonical-path predicate for payload members

`owned_files.canonical_relative` already rejects an absolute path, a drive, `//`, a
non-canonical spelling such as `bin//x` or `bin/./x`, a trailing slash, a backslash and any
`.` or `..` segment. `inventory.is_runtime_file` is the serving-layer predicate and cannot
import `lifecycle`. It will instead accept `bin/` followed by one or more segments, none of
which is empty, `.` or `..`, and no segment containing `/` or `\\`. Every admission caller
keeps using `is_runtime_file`, so the rule has one owner: `inventory.is_runtime_file` is the
single predicate that the candidate check, archive inventory check, manifest validation and
serving-digest check all call. `owned_files.canonical_relative` stays the authority for owned
payload paths in lifecycle code.

Alternative: call `owned_files.canonical_relative` in `candidate.validate`. Rejected: the
archive inventory check runs in `artifact._archive_blobs` before any candidate exists, and the
serving-digest check runs in `serving.inventory` which cannot import lifecycle. A predicate in
inventory is reachable by every caller without moving layers.

### D2. The watchdog terminates an alive child before spawning another

Before `spawn_proxy`, the watchdog calls `terminate()` on every retained child still running
and reaps it through `wait` bounded by a short deadline; a child that does not exit is left
for the next `_reap_children`. A watchdog-spawned child that has not yet begun listening has
no accepted connections to lose, so terminating it is safe. After a successful spawn the
watchdog retains only that new child.

### D3. CR-only blank line is an event boundary

`_pop_event` adds `b"\r\r"` to its separator tuple. `min(separators)` still picks the earliest
complete boundary; the event bytes and consumer parsing (`splitlines`) accept either line
ending. No change to downstream framing: the relayed bytes are the upstream bytes.

### D4. `Exchange.is_responses` is removed

Every `Exchange` is a Responses exchange. The field, the constructor argument at the one
production call site, the five test constructor calls, and the `else 0` / `else 1` sides of
the conditions go. `rate_limited` becomes `status_code == HTTPStatus.TOO_MANY_REQUESTS`; the
capacity, response-failed and retry-slot paths are unconditional.

### D5. Redundant exception subclasses are removed

`JSONDecodeError` and `UnicodeDecodeError` inherit `ValueError`; the tuple becomes
`TypeError, ValueError`.

### D6. Zero-length handoff body is a 400

`content_length <= 0` answers `400, "invalid handoff content length"`; only a length over the
limit answers 413. The existing test that pins `Content-Length: 0` to 413 changes to 400.

### D7. Ignored stale test caches are removed

The two directories hold only untracked, ignored `.pyc` files for source modules that no
longer exist. Removing them changes no tracked file.

### D8. Release metadata stays with the release Change

`VERSION` and `CHANGELOG.md` are not touched here.

## Risks / Trade-offs

- The canonical predicate is stricter than `startswith("bin/")`. A legitimate bundle with a
  nested `bin/_internal/...` path is still admitted (its segments are canonical); a path with
  a dot segment was never produced by the current builder.
- Terminating an alive listener child on spawn is a new behaviour only when the proxy was not
  up for at least one interval and the child had not exited. A healthy listener answers
  `is_proxy_up()` and no child is touched.
- `\r\r` parsing accepts an additional framing that some servers never send; no existing wire
  test uses lone `\r`, so no existing behaviour changes.

## Independent review answers

The review of `1c4a2c7c..fe2f28bd` raised two Important and four Minor findings.

- Important, surviving child: `_stop_children` now escalates to `child.kill()` and a second
  bounded wait when `terminate()` does not end the child within `CHILD_STOP_SECONDS`, and
  `run()` spawns a replacement only when no retained child remains alive (otherwise it logs
  `listener_spawn_deferred`). The test now models a child that exits on `terminate()`, and a
  second test pins the unresponsive child blocking the spawn.
- Important, test strength: the test now sets `poll()` through `wait()` and asserts the
  survivor blocks a new spawn; it failed against the previous code.
- Minor, CR split across chunks: the CR-only test is parametrized over chunk sizes 1, 2, 3
  and 4096.
- Minor, refusal wording: the scenario now says the refusal reports the payload file set or
  inventory as invalid, matching the three distinct messages.
- Minor, colon in a segment: left as is; the archive and candidate paths run through
  `owned_files.canonical_relative`, which already rejects a Windows drive prefix. The proxy's
  targets are macOS and Linux.
- Minor, sequential waits: the wait is bounded at `CHILD_STOP_SECONDS` per retained child and
  the retained list holds children this watchdog spawned; the kill escalation bounds a child
  that ignores `terminate()`.
