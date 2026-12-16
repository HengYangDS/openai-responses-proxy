## 1. Cooldown scope

- [ ] 1.1 Add a case to `tests/relay/test_cooldown_admission.py` that a catalog `GET` aimed at a
      cooling origin calls `upstream_exchange.open_readonly` once and relays the response, for both
      cooldown kinds. Done when it fails against the landed order and passes after 1.2.
- [ ] 1.2 Move the `_cooldown_active` call below the `is_catalog` branch in `relay.responses.relay`
      and give the helper the docstring its new scope deserves (D1). Done when 1.1 passes, the
      Responses refusal still precedes the body read at 1.3, and the relay tests pass.

## 2. The claims the predecessor stated

- [ ] 2.1 Add a case that a Responses request with no `Content-Length` — a body the proxy would
      refuse as framing — receives the cooldown refusal and reads no body byte (the case the
      predecessor's 1.1 named and never exercised). Done when it passes and the framing tests still
      pass.
- [ ] 2.2 Add a case that the cooldown refusal leaves `responses_received`, `request_sanitized`,
      `large_request` and the sanitization record at zero and counts the matching cooldown-hit
      counter. Done when it fails if any of those records runs and passes otherwise.

## 3. The reading's shape

- [ ] 3.1 Add a case that `supply.reading` carries no absolute path. Done when it fails against
      the current `root` field.
- [ ] 3.2 Remove `root` from `supply.reading` and regenerate `docs/evidence/supply-reading.json`
      with `mise run supply:write` (D3). Done when 3.1 passes, `mise run supply` reports no gap and
      `gaps` still reads the regenerated file.

## 4. Acceptance

- [ ] 4.1 `mise run quick` passes on the head this record closes. Done when the run exits 0.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order"). One independent review of the
whole Change answers its findings in this design (D1–D3) before the archive.
