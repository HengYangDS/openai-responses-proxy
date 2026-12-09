# Tasks

## 1. Unit injection

- [x] 1.1 Prove in `tests/lifecycle/supervision/process/test_termination.py`
      that `owned_process_alive` reports a live process with another creation
      time as not alive, on the test's own running process. Done when the test
      passes and fails while the creation-time comparison is removed. It does on
      `f6ac0c0a`.
- [x] 1.2 Inject a canonical current-schema journal with an unknown state and
      prove that `status` reports it invalid and that `recover`, `install`,
      `rollback` and `reload` refuse before any change, with every file under
      the isolated root byte for byte unchanged. Done when the test passes. It does
      on `f6ac0c0a`; it fails once the unknown state is admitted.
- [x] 1.3 Inject `ENOSPC` and `EIO` at the temporary file's creation, its
      write, `fsync` and the replacement in `owned_files.write_bytes`, and make
      the primitive name the failure (D3). Done when each case keeps the
      target's bytes or absence, leaves no temporary file and raises the named
      `InstallError`, and the test failed before the change. Sixteen cases pass on
      `435c4606`, each red before it.
- [x] 1.4 Make `owned_files` remove stale temporary files of a target when it
      writes it, when `purge_owned_files` disposes of it and when terminal
      cleanup removes the journal, keeping one whose process runs (D6). Done
      when tests of all three removals and of the kept file pass, and failed
      before the change. They pass on `d12e639b`.
- [x] 1.5 Route every journal write through one `records` function (D7). Done
      when `write_bytes` is called on the journal path only inside `records`
      and the lifecycle tests pass. Done on `53b6bfe4`.
- [x] 1.6 Enumerate every durable write of a fresh installation, an upgrade and
      a reverse rollback, failing it once and as a full disk, and recover with
      the health the listener would show (D2); write the journal before the
      transaction root (D4) and close a prepared transaction's own content
      (D5). Done when every write point recovers to the state before the
      transaction or to the finalized candidate with no transaction or
      temporary file left, and the test failed before the change at the
      points the exploratory run refused. All 81 write points of the three
      transitions pass on `336213ee`.

## 2. Native kill

- [x] 2.1 Add `tests/release/lifecycle/test_injection.py`, which kills the
      released executable's `install` once the candidate generation appears,
      its `rollback` once the reverse transaction's journal appears, and its
      `reload` once a successor listener appears, then runs `recover` (D8).
      Done when each test asserts the terminal state, no transaction or
      temporary file, unchanged service projections and a serving listener.
      They do on `5890b96d`; the first release run found only a leaked stderr
      pipe in the kill helper, which `5890b96d` closes.
- [x] 2.2 Run `nox -s release` under one host ticket. Done when it exits zero
      with the new tests passed, its START and DONE lines in the session's
      record. It exits zero on `5890b96d` with 78 passed and 1 skipped in
      3m46s; the ticket is queued 2026-12-09T14:41:25Z, admitted 15:16:34Z and
      released 15:20:43Z.

## 3. Records

- [x] 3.1 Record the fixes in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry names the refused first-write and full-disk states and the
      named write failure. It does on `72fc164f`.
- [x] 3.2 Re-read the supply immediately before the archive and apply any move
      it admits first, with its lock and Changelog line, rerunning 4.1. Done
      when the reading reports no admissible move. The reading of
      2026-12-09T15:30:16Z admits Node 26.15.0 and Renovate 45.20.7, and the
      owner's 「PBS 一起并入，按 3.2 走」 adds python-build-standalone 20261201
      for the locked 3.14.10; the reading of 2026-12-09T15:48:32Z admits no
      move. Both readings are kept under
      `build/runtime/work/supply-reading/`.

## 4. Verification

- [x] 4.1 Run `mise run quick`, the governance session, Vale, codespell, the
      quality session and `openspec validate --all --strict`. Done when each
      exits zero on the lane's last head that changes more than `tasks.md`.
      All six exit zero on `fc273861`: quick 167 passed with 7 subtests,
      governance, prose, spelling and quality rc=0, and ten of ten
      specifications validate; the lifecycle and command-line suites pass too
      (1058 passed, 5 skipped).
- [x] 4.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer. The review of
      `7849929d..ba2cef66` reports one Important and seven Minor findings. The
      Important one (a killed selector write left a temporary file that
      refused the next fresh install) and the journal temporary are fixed in
      `766d3028`, with tests that fail before and pass after; the rest are
      answered in `design.md`'s Review answers and the Changelog.
