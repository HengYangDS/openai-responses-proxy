## 1. The stated procedure

- [x] 1.1 `docs/governance/release-and-change-policy.md` states that a Change's ETHOS full proof stands in for
      `nox -s full`, with `governance` run in addition.
- [x] 1.2 `CONTRIBUTING.md` states what a Change runs before its proof is queued: `governance`, and the dependency
      tasks when it edits the dependency proposal policy or an input it reads; `AGENTS.md` and `README.md` point to it.
- [x] 1.3 The landing order in `docs/operations/forge-operations.md` ends with each peer's CI runs for the refs it
      published, and a landing is complete on a peer once those runs have passed.

## 2. Verification

- [x] 2.1 The pre-queue checks pass on the lane head. They passed on `77cb7ae9`.
- [x] 2.2 One fresh independent review of the whole Change is answered in code or design. A fresh review of
      `6d3be656` returned no Critical finding and four Important ones; all are answered in `77cb7ae9`.
- [x] 2.3 The full ETHOS proof passes on the lane head. It passed on `77cb7ae9` with ten gates, attestation
      `e374992b`.
