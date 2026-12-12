# Tasks

Evidence paths below are relative to the root checkout's ignored
`build/ethos/proxy-358ac825/` (`/Users/yheng/projects/openai-responses-proxy`).

## 1. Bound the wall clock by liveness

- [x] 1.1 Declare the bound. Done when `tests/serving/handoff/fixtures.py` declares `LIVENESS_SECONDS = 2.0` with
      a comment stating the rule of design D1.
- [x] 1.2 Replace each row's own bound. Done when every test in the design's Context table asserts
      `elapsed < LIVENESS_SECONDS` (or its `time.monotonic()` equivalent) and no other number, and the non-native
      files pass.
- [x] 1.3 Record the timeout the stalled write is armed with. Done when the catalog stalled-writer test runs on a
      stepped clock that moves 0.01 s per upstream read, records `connection.gettimeout()` at each `wfile.write`,
      asserts `write_timeouts == [pytest.approx(0.03)]` and that the connection is back at 0.3 when the exchange ends,
      reads liveness from `time.perf_counter()`, and the file passes. Done in `b64a4854` after the review (design,
      "Review" 1–3); `d3-restored-20261212T163326Z.log`.
- [x] 1.4 Raise the native per-read timeout. Done when the native frozen-exchange cases set
      `ctx.upstream_read_timeout = 2 * LIVENESS_SECONDS` and pass against the released 8.0.7 macOS executable. On
      `b64a4854` its 7 cases passed in 45.13 s at nice 15 (`native-frozen-b64a4854-20261212T163447Z.log`).

## 2. Prove the refused paths still fail

- [x] 2.1 Renew the budget. Done when a temporary source change that lets the exchange budget expire makes both
      slow-framing tests fail at their status, code or output assertions, and the restored files pass; both readings
      are kept. The planned site was wrong: a fixed `_remaining` in `relay/upstream.py` only serves connect, send and
      resolution, so it failed six setup tests (expired DNS result, address fallback, verified TLS twice, stalled
      TLS, request-body send) and left both framing tests passing (`sabotage-fixed-remaining-20261212T154226Z.log`). The faithful change gives the two places the budget is born,
      `Exchange.deadline`'s factory and `responses.relay`'s catalog deadline, 60 s instead of the configured value.
      Both framing tests then failed: transport `assert [503] == [504]` for headers, chunk-size and chunk-trailer over
      HTTP and HTTPS (`invalid_responses_success_body`, `invalid_terminal_json`), and stream-chunk-size at its exact
      output; catalog `assert [200] == [504]` and `[403] == [504]` for headers, and the output `b'4\r\nkeep\r…'`
      against `b'4\r\nkeep\r\n'` for the body (`sabotage-budget-60s-20261212T155329Z.log`, 25 failed and 28
      passed). The restored files pass 53 (`restored-framing-20261212T155415Z.log`).
- [x] 2.2 Arm the stalled write wrongly. Done when a temporary `_arm_write_timeout` in `relay/downstream.py` that
      arms the original timeout, and one that arms a fresh 0.04 s, each make the stalled-writer test fail at its
      armed-write assertion, and the restored file passes; the readings are kept. `[0.3]` and `[0.04]` were recorded
      against `0.03` (`d3-armed-original-20261212T163324Z.log`, `d3-armed-fresh-budget-20261212T163325Z.log`); the
      restored file passes (`d3-restored-20261212T163326Z.log`).
- [x] 2.3 Drop the handoff receive bound. Done when a temporary 60 s receive timeout in `serving/control.py` makes
      the stalled-envelope test fail at its `408` assertion, and the restored file passes; both readings are kept. The
      handler answered `send_error(400, 'incomplete handoff request')` against the asserted 408
      (`sabotage-unbounded-receive-20261212T155450Z.log`); the restored files pass 88
      (`restored-control-20261212T155536Z.log`).
- [x] 2.4 Repeat the changed files under load. Done when ten consecutive runs of the non-native changed files at
      nice 15 all pass. On `b64a4854` all ten passed 88 with 33 subtests, in 15.88–16.74 s each
      (`load-b64a4854-01-20261212T163533Z.log` … `load-b64a4854-10-20261212T163806Z.log`).

## 3. Verify the change

- [x] 3.1 Run `mise run quick` and the repository's governance and specification gates on the final head. Done when
      each exits 0. On `f31544b7` the gates exited 0 in the prequeue (governance, prose, spelling, quality, the
      `tests/quality` rules and the changed tests), OpenSpec `validate --all --strict` reported 10 passed and 0
      failed, and `mise run quick` exited 0 with 646 passed, 26 deselected and 7 subtests in 36.79 s
      (`quick-f31544b7-20261212T164116Z.log`). An earlier run on `cd25d199` also passed
      (`quick-cd25d199-20261212T161803Z.log`), before the review's fixes.
- [x] 3.2 Read one independent review of the change by a fresh session that has not seen it, and answer it. Done
      when every finding is answered in code or in `design.md` under "Review". The review of `8a79adf0` is answered
      there and in `b64a4854`.
