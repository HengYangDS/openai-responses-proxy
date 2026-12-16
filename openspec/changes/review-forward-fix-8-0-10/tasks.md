## 1. Cooldown scope

- [x] 1.1 Add a case to `tests/relay/test_cooldown_admission.py` that a catalog `GET` aimed at a
      cooling origin calls `upstream_exchange.open_readonly` once and relays the response, for both
      cooldown kinds. Done when it fails against the landed order and passes after 1.2.
      (754e8390: both cases failed with `open_readonly` called zero times.)
- [x] 1.2 Move the `_cooldown_active` call below the `is_catalog` branch in `relay.responses.relay`
      (D1). Done when 1.1 passes, the two refusal cases in the same file still meet the refusal
      before any body byte, and the relay tests pass. (754e8390. The helper's docstring already
      read "one Responses request", which is the new scope, so it stayed. Deleting the call fails
      6 of 8; `tests/relay` ran 466 passed with its native session excluded, which needs
      `OPENAI_RESPONSES_PROXY_EXECUTABLE`.)

## 2. The claims the predecessor stated

- [x] 2.1 Add a case that a Responses request with no `Content-Length` — a body the proxy would
      refuse as framing — receives the cooldown refusal and reads no body byte (the case the
      predecessor's 1.1 named and never exercised). Done when it passes and the framing tests still
      pass. (754e8390; the framing tests are inside the 466.)
- [x] 2.2 Add a case that the refusal counts only its own hit: one `*_cooldown_hits` counter,
      `responses_received` at zero, and no sanitization record. The `request_sanitized` and
      `large_request` strings are log events inside the sanitizer, not counters, so the empty
      record is what proves neither ran. (754e8390; with the refusal removed the counter read 0.)

## 3. The reading's shape

- [x] 3.1 Add a case that `supply.reading` carries no absolute path. Done when it fails against
      the current `root` field. (54493e7e: failed on `/private/var/…` before the field went.)
- [x] 3.2 Remove `root` from `supply.reading` and regenerate `docs/evidence/supply-reading.json`
      with `mise run supply:write` (D3). Done when 3.1 passes, `mise run supply` reports no gap and
      `gaps` still reads the regenerated file. (54493e7e: `mise run supply` reads 48 rows, 0 moves
      due, 4 held; `supply.gaps` returns `()`.)

## 4. Acceptance

- [x] 4.1 `mise run quick` passes on the head this record closes. Done when the run exits 0.
      (40e8cb22, one host ticket: 654 passed, 26 deselected, 7 subtests in 40.86 s.)
