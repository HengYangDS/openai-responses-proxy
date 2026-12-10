# Tasks

## 1. The acceptance

- [x] 1.1 `nox -s performance` passed every budget of `.config/checks/performance/policy.toml` on the frozen candidate at this head under one host ticket (queued 2026-12-10T00:47:09Z, released 00:49:34Z); the values are the DR-0006 amendment's table and the raw output is `build/performance/latency.json`, `build/performance/memory.json`.
- [x] 1.2 The hosted performance job of the same product source is `Verify branch source / Performance`, success on `4e69e4bf` (GitHub run 48434424160); GitLab's `verify-performance-accepted` succeeded in pipeline 22637 at the same commit, and `git diff 4e69e4bf -- src tools noxfile.py` is empty at this head.
- [x] 1.3 DR-0006 carries the accepted result as its 2026-12-10 amendment, naming the measured values, the budgets, the commits and the runs.
