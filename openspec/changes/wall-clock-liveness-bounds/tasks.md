# Tasks

Evidence paths below are relative to the root checkout's ignored
`build/ethos/proxy-358ac825/` (`/Users/yheng/projects/openai-responses-proxy`).

## 1. Bound the wall clock by liveness

- [x] 1.1 Declare the bound. Done when `tests/serving/handoff/fixtures.py` declares `LIVENESS_SECONDS = 2.0` with
      a comment stating the rule of design D1.
- [x] 1.2 Replace each row's own bound. Done when every test in the design's Context table asserts
      `elapsed < LIVENESS_SECONDS` (or its `time.monotonic()` equivalent) and no other number, and the non-native
      files pass.
- [x] 1.3 Record the armed writes of the stalled native writer. Done when the catalog test records every
      `settimeout` value on the downstream connection, asserts each write is armed with a positive value of at most
      0.04 and the last call restores 0.3, and the file passes.
- [x] 1.4 Raise the native per-read timeout. Done when the native frozen-exchange cases set
      `ctx.upstream_read_timeout = 2 * LIVENESS_SECONDS` and pass against the released 8.0.7 macOS executable.

## 2. Prove the refused paths still fail

- [x] 2.1 Renew the budget. Done when a temporary source change that lets the exchange budget expire makes both
      slow-framing tests fail at their status, code or output assertions, and the restored files pass; both readings
      are kept. The planned site was wrong: a fixed `_remaining` in `relay/upstream.py` only serves connect and send, so
      it failed six TLS, DNS and body-send tests and left both framing tests passing. The faithful change gives the
      two places the budget is born — `Exchange.deadline`'s factory and `responses.relay`'s catalog deadline — 60 s
      instead of the configured value. Both framing tests then failed on their assertions: transport
      `assert [503] == [504]` for chunk-trailer and `[502] == [504]` for the other phases, catalog
      `assert [200] == [504]` and `assert [403] == [504]` with the output `b'4\r\nkeep\r…'` against `b'4\r\nkeep\r\n'`
      (`sabotage-renewed-budget-20261212T161200Z.log`: 25 failed, 28 passed); the restored files pass 53
      (`restored-framing-20261212T161600Z.log`).
- [x] 2.2 Arm downstream writes with the connection's own timeout. Done when a temporary `_arm_write_timeout` in
      `relay/downstream.py` that arms the original timeout makes the stalled-writer test fail at the armed-write
      assertion, and the restored file passes; both readings are kept.
- [x] 2.3 Drop the handoff receive bound. Done when a temporary 60 s receive timeout in `serving/control.py` makes
      the stalled-envelope test fail at its `408` assertion, and the restored file passes; both readings are kept.
- [x] 2.4 Repeat the changed files under load. Done when ten consecutive runs of the non-native changed files at
      nice 15 all pass.

## 3. Verify the change

- [x] 3.1 Run `mise run quick` and the repository's governance and specification gates. Done when each exits 0. On
      `cd25d199`, under ticket `01797092301645790000-12553-2893d87329894073.json` (queued 16:16:50Z, admitted
      16:18:03Z, released 16:18:24Z), `mise run quick` exited 0 with 646 passed, 26 deselected, 7 subtests passed in
      37.71 s (`quick-cd25d199-20261213T001600Z.log`); the prequeue checks (governance, prose, spelling, quality,
      rules, focused) exited 0 on the same head; strict OpenSpec validation reported 10 passed, 0 failed.
- [ ] 3.2 Read one independent review of the change by a fresh session that has not seen it, and answer it. Done
      when every finding is answered in code or in `design.md` under "Review".
