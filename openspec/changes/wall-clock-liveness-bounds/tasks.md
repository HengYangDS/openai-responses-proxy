# Tasks

Evidence paths below are relative to the root checkout's ignored
`build/ethos/proxy-358ac825/` (`/Users/yheng/projects/openai-responses-proxy`).

## 1. Bound the wall clock by liveness

- [ ] 1.1 Declare the bound. Done when `tests/serving/handoff/fixtures.py` declares `LIVENESS_SECONDS = 2.0` with
      a comment stating the rule of design D1.
- [ ] 1.2 Replace each row's own bound. Done when every test in the design's Context table asserts
      `elapsed < LIVENESS_SECONDS` (or its `time.monotonic()` equivalent) and no other number, and the non-native
      files pass.
- [ ] 1.3 Record the armed writes of the stalled native writer. Done when the catalog test records every
      `settimeout` value on the downstream connection, asserts each write is armed with a positive value of at most
      0.04 and the last call restores 0.3, and the file passes.
- [ ] 1.4 Raise the native per-read timeout. Done when the native frozen-exchange cases set
      `ctx.upstream_read_timeout = 2 * LIVENESS_SECONDS` and pass against the released 8.0.7 macOS executable.

## 2. Prove the refused paths still fail

- [ ] 2.1 Renew the budget per operation. Done when a temporary `_remaining` in `relay/upstream.py` that returns a
      fixed 0.25 makes both slow-framing tests fail at their status, code or output assertions, and the restored
      file passes; both readings are kept.
- [ ] 2.2 Arm downstream writes with the connection's own timeout. Done when a temporary `_arm_write_timeout` in
      `relay/downstream.py` that arms the original timeout makes the stalled-writer test fail at the armed-write
      assertion, and the restored file passes; both readings are kept.
- [ ] 2.3 Drop the handoff receive bound. Done when a temporary 60 s receive timeout in `serving/control.py` makes
      the stalled-envelope test fail at its `408` assertion, and the restored file passes; both readings are kept.
- [ ] 2.4 Repeat the changed files under load. Done when ten consecutive runs of the non-native changed files at
      nice 15 all pass.

## 3. Verify the change

- [ ] 3.1 Run `mise run quick` and the repository's governance and specification gates. Done when each exits 0.
- [ ] 3.2 Read one independent review of the change by a fresh session that has not seen it, and answer it. Done
      when every finding is answered in code or in `design.md` under "Review".
