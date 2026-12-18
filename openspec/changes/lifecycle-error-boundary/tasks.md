# Tasks

## 1. Damaged-state test matrix

- [x] 1.1 Add a damaged-state matrix test module under `tests/lifecycle/` that corrupts the selector, journal (array `state`/`phase`), installed manifest (invalid UTF-8), owned path (NUL), temporary name (out-of-range PID), launch-agent plist (non-XML and truncated XML), and a zlib-corrupt release archive, and asserts each boundary raises `InstallError` or returns `invalid`, never an unhandled exception. Done when the new tests fail against the current code with the raw exceptions.
- [x] 1.2 Extend the supervision tests to make `plutil -lint` and `systemctl --user daemon-reload` exit nonzero and to assert `InstallError` naming the command. Done when those tests fail against the current code with `CalledProcessError`.
- [x] 1.3 Add tests for `status` and `doctor` on a corrupt selector (an `invalid` state and a next step that is not `doctor`), projection restore on a failed link, and the upgrade dual-cause error. Done when those tests fail against the current code.

## 2. Lifecycle boundary conversions

- [x] 2.1 `lifecycle/records.py`, `lifecycle/owned_files.py`, `lifecycle/projection.py`: type-check journal fields before membership, reject NUL in canonical paths, bound the temporary PID and ignore vanished temporaries, convert manifest decode failures, remove the dead file-set check and redundant string check. Done when 1.1 passes for these boundaries.
- [x] 2.2 `lifecycle/candidate.py`, `lifecycle/artifact.py`: convert read-back and archive extraction failures (`OSError`, `zlib.error`), read the trust anchor once and use the same bytes for the verifier and `trust_anchor_sha256`, and name the exit code in the prewarm failure without exposing native stderr. Done when 1.1 passes for these boundaries.
- [x] 2.3 `lifecycle/control.py`: map a corrupt selector in `status` and `installed_names` to `invalid` with a next step other than `doctor`. Done when 1.3's status and doctor tests pass.
- [x] 2.4 `lifecycle/command.py`, `lifecycle/deployment/handoff.py`, `lifecycle/deployment/apply.py`, `lifecycle/transaction/completion.py`: convert projection and restore failures, handoff metadata decode, missing manifest keys, and report both causes when preservation or rollback also fails. Done when 1.1 and 1.3 pass for these boundaries.
- [x] 2.5 `lifecycle/supervision/linux.py`, `lifecycle/supervision/macos.py`: convert `plutil` and `daemon-reload` failures, catch the plist parse error, and guard the bootout directory creation. Done when 1.2 passes.

## 3. Verification and closeout

- [x] 3.1 Run the lifecycle test suites, then `mise run quick` and the formatting/type checks; update tasks above. Done when all pass.
- [x] 3.2 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
