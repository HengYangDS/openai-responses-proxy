# Tasks

Evidence paths below are relative to the root checkout's ignored
`build/ethos/proxy-358ac825/` (`/Users/yheng/projects/openai-responses-proxy`).

## 1. Make the stalled-TLS assertion deterministic

- [x] 1.1 Record the timeout armed on the handshake socket. Done when
      `test_stalled_tls_handshake_arms_only_the_remaining_budget` records `sock.gettimeout()` in a patched
      `wrap_socket` of a client context patched into `upstream_exchange._TLS_CONTEXT`, asserts
      `len(tls_budgets) == 1` and `tls_budgets[0] == pytest.approx(0.15, abs=0.01)`, and the whole file
      `tests/relay/test_transport_deadline.py` passes. The file's 21 tests passed
      (`stalled-tls-green-file3-043829Z.log`).
- [x] 1.2 Bound the wall clock by liveness. Done when the same test asserts `elapsed < 2.0` with a message naming the
      0.4 s exchange, keeps the 504 and `upstream_deadline_exceeded` assertions, and the whole file passes. The same
      green log records it.- [x] 1.3 Prove the new assertion can fail. Done when a temporary change to `upstream.py` that arms the handshake
      with the full timeout makes the run fail at the budget assertion, the restored file makes it pass, and both
      readings are kept. The sabotaged run failed with `handshake armed with [0.4] of a 0.4s exchange` after the 504
      and code assertions passed (`stalled-tls-red3-043811Z.log`); the restored file has no diff and the file passes
      (`stalled-tls-green-file3-043829Z.log`).
- [x] 1.4 Repeat the test under load. Done when ten consecutive runs at nice 15 all pass. 10/10 passed with a call
      time of 0.16 s (`stall3-1.log` … `stall3-10.log`).

## 2. Verify the change

- [x] 2.1 Run `mise run quick` and the repository's governance and specification gates. Done when each exits 0. On
      `dab9e129` all exited 0: `mise run quick` 646 passed in 44.07 s under ticket
      `01797050540516988000-70667-e59d82a1d1adbfeb.json` (`quick-dab9e129-20261212T044219Z.log`), governance and
      strict validation (`governance-044021Z.log`, `openspec-validate-044021Z.log`).
- [x] 2.2 Read one independent review of the change by a fresh session that has not seen it, and answer it. Done when
      every finding is answered in code or in `design.md` under "Review". The review of 2026-12-12 is answered
      there.
