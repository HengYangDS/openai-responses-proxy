# The review of 8.0.10, answered

## Context

`relay-hygiene-followup` moved the cooldown refusal ahead of the request body by
calling `_cooldown_active(handler, request_id, target)` right after the route and
method were admitted. Its design named "the model catalog included" as part of
that move, but the requirement it serves keeps the cooldown to one origin and to
the Responses resource: "The cooldown SHALL not block another origin or
non-Responses resource." In 8.0.9 `relay` returned from the catalog branch before
the cooldown was consulted.

The same commit series rewrote `docs/evidence/supply-reading.json` through
`mise run supply`, which writes `"root": str(root)` — the absolute path of the
worktree that ran it. Every release and every refresh rewrites that file.

The review also asked for proof of two statements the release Changelog makes,
and for one sentence of it to be corrected.

## Goals / Non-Goals

**Goals:** the code says what the accepted spec says; every behaviour the
predecessor's Changelog claims for the cooldown is pinned by a test; a governed
reading carries no local path.

**Non-Goals:** any change to what a cooldown does to a Responses request, to the
counter names, or to the catalog's own deadline and byte bounds. Blocking the
catalog during a cooldown is a product decision that needs its own requirement;
it is not this Change's.

## Decisions

### D1. The cooldown stays ahead of the Responses body and moves below the catalog branch

`relay` calls `_cooldown_active` after the `is_catalog` branch, which returns
first. A Responses request still meets the refusal before `_read_responses_body`;
a catalog request reaches `_relay_catalog` as in 8.0.9.

Alternatives: keep the refusal for the catalog and amend the spec. Rejected for
this Change: no requirement asks for it, and a spec change of that kind is its
own proposal, scenario and test. If the catalog should be blocked, that is a
later Change.

### D2. Each claim the predecessor made gets the test that would fail without it

- A catalog `GET` to a cooling origin opens the upstream once and relays: the
  test that fails against the landed order.
- A Responses request with no `Content-Length`, whose body `_read_responses_body`
  would refuse as framing, receives the cooldown refusal: the order the
  requirement's scenario states with "or refuse by framing".
- The refusal leaves `responses_received`, `request_sanitized`, `large_request`
  and the sanitization record at zero, and counts
  `provider_unavailable_cooldown_hits` or `provider_rate_limit_cooldown_hits`:
  the sentence the release Changelog will carry.

The retry wording needs no test and no code change: the code is right and the
release Changelog's sentence is wrong, so it is corrected in the release Change,
where that sentence lives.

### D3. The reading names no local path

`supply.reading` stops emitting `root`. Nothing reads it: `gaps` compares the
schema version, the age, the rows, the moves, the holds and the read time, and
no test asserts the field. `docs/evidence/supply-reading.json` is regenerated in
the same commit. Provenance that a reader could use is the repository, not the
absolute path of one worktree.

## Risks / Trade-offs

- The catalog is relayed to a cooling origin, so a client that refreshes models
  during an outage still pays one upstream round trip per refresh. That is what
  8.0.9 did and what the requirement asks for; the catalog keeps its own
  deadline and byte bound.
- A test that asserts a counter is unreached can pass for the wrong reason if the
  refusal never happens. Each test also asserts the refusal's status and error
  code, so a silent success fails it.
- Dropping `root` narrows the reading's shape. A consumer outside this repository
  that read it would see one field fewer; the file is governed evidence rather
  than an interface, and no declared consumer reads it.

### The review's five findings

1. Catalog blocked by the cooldown — fixed in D1, with the test D2 names.
2. Framing precedence untested and unstated in the Changelog — test in D2; the
   Changelog sentence is added in the release Change, where the Changelog lives.
3. Retry wording overstates — the sentence is corrected in the release Change;
   no code change.
4. Local path in governed evidence — fixed in D3.
5. Counter movement asserted nowhere — test in D2.
