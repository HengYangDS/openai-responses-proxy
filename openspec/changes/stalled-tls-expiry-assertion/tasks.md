# Tasks

## 1. Make the stalled-TLS assertion deterministic

- [x] 1.1 Record the timeout armed on the handshake socket. Done when
      `test_stalled_tls_handshake_closes_within_the_remaining_wall_clock_budget` records `sock.gettimeout()` in a
      patched `wrap_socket` of a client context patched into `upstream_exchange._TLS_CONTEXT`, asserts
      `0 < budget <= 0.2`, and the whole file `tests/relay/test_transport_deadline.py` passes. The test does, and the
      file's 21 tests passed (`build/ethos/proxy-358ac825/stalled-tls-green-032639Z.log`).
- [x] 1.2 Bound the wall clock by liveness. Done when the same test asserts `elapsed < 2.0` with a message naming the
      0.4 s exchange, keeps the 504 and `upstream_deadline_exceeded` assertions, and the whole file passes. The same
      green log records it.
- [x] 1.3 Prove the new assertion can fail. Done when a temporary change to `upstream.py` that arms the handshake
      with the full timeout makes the run fail at the budget assertion, the restored file makes it pass, and both
      readings are kept in `build/ethos/proxy-358ac825/`. The sabotaged run failed with
      `handshake armed with [0.399760083] of a 0.4s exchange` after the 504 and code assertions passed
      (`stalled-tls-red-032639Z.log`); the restored file has no diff and the file passes (`stalled-tls-green-032639Z.log`).
- [x] 1.4 Repeat the test under load. Done when ten consecutive runs at nice 15 all pass. 10/10 passed
      (`stall-1.log` … `stall-10.log`).

## 2. Verify the change

- [ ] 2.1 Run `mise run quick` and the repository's governance and specification gates. Done when each exits 0.
- [ ] 2.2 Read one independent review of the change by a fresh session that has not seen it. Done when every
      Important finding is answered in code or in `design.md` under "Review".
