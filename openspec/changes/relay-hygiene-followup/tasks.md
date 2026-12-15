## 1. Cooldown precedes body admission

- [x] 1.1 Add a test to `tests/relay/` that a Responses request aimed at a cooling origin receives
      the cooldown refusal and reads no request body, with a body that would otherwise be refused
      by framing (for example, no `Content-Length`). Done when it fails against the current order
      and passes after 1.2.
- [x] 1.2 Give `_cooldown_active` the handler, request id and target, and call it before
      `_read_responses_body` (D1). Done when 1.1's test and the relay tests pass.

## 2. Attempt-loop cleanup

- [x] 2.1 Delete `Exchange.response`, the `accepted` outcome and its branch (D4). Done when a
      whole-tree search finds no reference and the relay tests pass.
- [x] 2.2 Compute the recovery transport error code once from its one condition (D3). Done when
      the existing tests for both codes, `input_capacity_recovery_transport_error` and
      `input_variant_recovery_transport_error`, pass unchanged.

## 3. Cooldown cache

- [x] 3.1 Withdrawn on evidence (D2): the sort keeps the cache in expiry order and the linear purge
      already dominates its cost, so recency eviction would only change which keys survive when two
      cooldowns differ. No test and no code change.
- [x] 3.2 Withdrawn with 3.1.

## 4. Budget and log clarity

- [x] 4.1 State the retry-budget arithmetic once, with the reason the compaction stages are
      excluded (D5). Done when no behaviour changes and the relay tests pass.
- [x] 4.2 Report the retry attempt against the attempts the loop allows. Done when the tests that
      assert the retry log line pass with the new denominator.

## 5. Setting readers and connection pool

- [x] 5.1 Withdrawn on evidence (D6): `test_runtime_settings_have_one_owner_and_strict_validation`
      requires `ConfigurationError` for a boolean `PROXY_PORT_ENV` and `WATCHDOG_MAX_BACKOFF_ENV`,
      so the checks are a pinned input-type contract and `int(True)` must not read as `1`.
- [x] 5.2 Skipped (D6): the pool branch is correct and the connection-reuse tests pin it.

## 6. Acceptance

- [x] 6.1 Withdrawn (D7): `VERSION` and `CHANGELOG.md` move in a release Change after this one
      lands, in the order the release policy states; this Change records no version.
- [x] 6.2 Answer one fresh independent review of the whole Change in code or design. Done when
      every finding has an answer. Reviewed 2026-12-16: no Critical, three Important, seven Minor;
      the answers are in design D8 and in the tests that pin them.
- [ ] 6.3 Pass the ETHOS full proof under a host ticket, then land on both Forges' `dev`. Done when
      both `dev` branches hold the head and their pipelines are green. Landing waits on the owner,
      because a push to a shared branch is outward-facing.
