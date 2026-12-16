# Proposal

## Why

The independent review of release 8.0.10 read the landed relay change
(`relay-hygiene-followup`, archived at `acc9444f`) against its accepted spec and
found two defects the change left behind.

1. `relay.responses.relay` asks `_cooldown_active` before the route split, so a
   `GET` on `models` to a cooling origin now receives the local refusal. The
   requirement it belongs to says the cooldown "SHALL not block another origin
   or non-Responses resource", and 8.0.9 relayed the catalog. The archived
   design claimed the catalog was included, but the accepted spec never said so:
   code and spec disagree.
2. `docs/evidence/supply-reading.json` carries `"root": "/Users/…"`, the
   worktree that wrote the reading, and `mise run supply` rewrites it at every
   release. `release-and-change-policy` forbids writing a local path into
   product source.

The review also found three claims the change states without proof: the order in
which a cooldown refusal answers a body that would also fail framing, the
counters the release Changelog says the refusal leaves alone, and the retry
wording, which overstates because an input-variant recovery still counts against
the transient ceiling.

## What Changes

- The cooldown check moves below the catalog branch. A `GET` on `models` relays
  as in 8.0.9 while its origin cools down; a Responses request is still refused
  before one byte of its body is read.
- Three cases pin what the predecessor left implicit: a catalog request during a
  cooldown reaches the scripted upstream once, and its `200` and body reach the
  client through the real listener; a Responses request whose body would also be
  refused by framing receives the cooldown refusal and reads no body byte; the
  refusal answers before the body is read, so the log carries its own event and
  no `request_sanitized`, `responses_received` stays at zero, and the matching
  cooldown-hit counter counts one.
- `tools/quality/supply.reading` stops writing the worktree's absolute path into
  the governed reading, and the regenerated `docs/evidence/supply-reading.json`
  drops it. Nothing reads the field.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the Change restores conformance with `provider-portable-responses`, whose
cooldown requirement already excludes a non-Responses resource and whose scenario
already puts the refusal ahead of the body. The Change sets `skip_specs`.

## Impact

- `relay/responses.py`: one call moves; the helper's docstring already reads "one Responses request", which is the scope it keeps.
- `tests/relay/test_cooldown_admission.py`: three cases added and one extended.
- `tools/quality/supply.py` and `docs/evidence/supply-reading.json`: the `root`
  field leaves the reading.
- No status, error code, counter name, log field or public grammar changes. The
  catalog's behaviour returns to 8.0.9's. Release 8.0.10 states both fixes in
  its Changelog after this Change lands; the release Change also deletes the
  catalog bullet it wrote, which promises the opposite.
