# Design

## Context

`process-ownership` requires that an unproved exit keeps its failure phase and never becomes
proof of exit, and `runtime-upgrade` requires exact ownership for install, reload, uninstall and
rollback. The process helpers in `lifecycle/supervision/process.py` currently collapse three
different outcomes into one `False` or `[]`: the process is gone, the process is alive, and the
process could not be observed. Callers act on that collapsed value as if it were proof.

## Goals / Non-Goals

- Goal: an unreadable process, an unreadable process table and an unproved listener never produce
  "exited" or "absent"; the caller receives `InstallError` and refuses.
- Goal: a vanished process is proven exited in `terminate_executable` and no longer reported as an
  unproved exit.
- Goal: `wait_for_serving_runtime` accepts only a PID that is both the sole verified listener and a
  captured executable generation.
- Goal: `rollback` refuses before writing the rollback journal when the successor is unproved.
- Goal: every native tool subprocess call is bounded and names its step on timeout.
- Non-goal: the transaction and recovery state machine, protocol correctness or any later phase of
  the 2026-12-17 plan.
- Non-goal: any change to the CLI surface, storage layout or wire protocol.

## Decisions

### D1 — Exit proof is a separate predicate that raises on unproved observation

`owned_process_exited(owned)` returns `True` only for a proven exit: `NoSuchProcess`, a
`ZombieProcess`, a zombie status, a not-running process, or a different finite creation time. Any
other failure (`AccessDenied`, `OSError`, a non-numeric or non-finite observation) raises
`InstallError("native process exit is unproved: ...")`. `owned_process_alive` is the negation of
the proven exit and therefore also raises when the process cannot be read. `wait_for_exit` loops
while exit is not proven: an unreadable observation propagates the error and the wait refuses, and
the deadline still returns `False` without claiming a survivor. `_created_at` rejects non-finite
values, so a NaN creation time cannot compare unequal and masquerade as a changed generation.

### D2 — Termination distinguishes gone, unproved and not-ours

`terminate_executable` reads the PID once: `NoSuchProcess` is a proven exit (`True`); an unreadable
argv or executable raises `InstallError` with the failure phase; an inspectable PID that names
another program returns `False`, as before. The existing `_NativeRuntime.terminate_runtime`
branch on `False` ("exit is unproved") stays for that last case only. `session` cleanup and Linux
watchdog removal keep the same contract.

### D3 — Enumeration and identity helpers raise instead of returning empty

`_process_inventory` and `listener_pids` let a failed `process_iter` raise `InstallError` naming
the step; a single unreadable candidate is still skipped because other users' processes cannot be
inspected. `pids_naming_executable` uses the argv already read by the inventory, removing the
second `psutil.Process` re-read and its PID-reuse window. `pid_names_executable` returns `False`
only after an inspectable PID is proven to name another program; an unreadable PID raises
`InstallError`. This is why `verified_proxy_listener_pids` now refuses an unverifiable listener
rather than dropping it from the list.

### D4 — Serving identity requires both proofs

`wait_for_serving_runtime` requires `verified_proxy_listener_pids(ctx) == [pid]` **and**
`capture_executable(pid, ...)` is not `None`. The health JSON is self-reported by whichever
process answers on the port, so it cannot substitute for the operating system's listener table;
and the listener table alone cannot prove the executable generation. The existing fallback test
for a lagging TCP inventory is replaced with a refusal test for a non-listener candidate; a real
listener that the inventory has not yet reported is waited for like any other pending proof.

### D5 — Rollback checks the successor before starting the transaction

`apply.rollback` verifies, before `begin_rollback_transaction` writes the journal: the runtime
reader returns a snapshot with a positive integer PID that supports handoff, a selected generation
exists, and `handoff.capture_source_listener` captures the listener and proves it alive. The
existing health-only check is reused and extended through the existing helpers; a failure raises
`InstallError("rollback requires a verified running successor: ...")` with no journal written.
The post-install result check stays as a second guard.

### D6 — One bounded timeout for native commands

`macos.py`, `linux.py` and the `ssh-keygen` calls in `artifact.py` pass a 30-second timeout to
every `subprocess.run`. Each module wraps the call that can time out so `subprocess.TimeoutExpired`
becomes `InstallError("<step> timed out")`, keeping the existing failure vocabulary and naming
the step; the child is killed by `subprocess.run` on expiry. The prewarm call already has its own
bounded timeout and is unchanged.

### D7 — The watchdog logs one refusal

When runtime ownership is invalid, the watchdog logs `event=listener_start_refused
reason=invalid_runtime_ownership` and sets `available = True`; it no longer flows into the
`transaction_pending` branch, so the same iteration does not also log a deferred transaction.
A real pending transaction keeps its `transaction_pending` line.

## Risks / Trade-offs

- Raising `InstallError` where the old code returned `False` or `[]` can turn a previously
  tolerated observation failure into a refused lifecycle step; this is intended for proofs,
  and callers that only need best-effort data keep their own skip rules.
- A bounded timeout can refuse a slow but healthy native command; 30 seconds is well above
  the observed durations and matches the prewarm bound.
- Checking the running successor before opening the rollback transaction adds one read of
  runtime state; a racing crash between the check and the first transaction write is still
  caught by the existing post-install verification.
