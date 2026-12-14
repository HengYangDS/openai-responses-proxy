# Tasks

## 1. The move

- [x] 1.1 Move each page to its role's home (D1). Done when
      `docs/governance/evidence-policy.md`, `docs/guides/forge-operations.md`,
      `docs/research/README.md`, `docs/research/listen-queue-measurement.md` and
      `docs/research/windows-real-machine-validation.md` exist as moves, and
      `docs/evidence/` holds only `supply-reading.json` — `afb361f1` records
      four renames and the rewritten research index.
- [x] 1.2 Rewrite each moved page's `part_of` relation and the research index
      (D3). Done when every moved page's `part_of` resolves and
      `docs/research/README.md` links both observations and the evidence policy
      at its new path — read back in `afb361f1`.
- [x] 1.3 Repair every reference in the same commit (D4). Done when `git grep`
      over the tracked tree finds no reference to a moved page outside
      `openspec/changes/archive/` and this Change's own documents, and
      `tests/quality/repository/test_publication.py` passes — the grep found
      only this Change's record and `CHANGELOG.md`'s own line announcing the
      removal, and the file's 23 tests passed.
- [x] 1.4 Record the move in `## [Unreleased]` of `CHANGELOG.md` — `afb361f1`.
- [x] 1.5 Give the governance home an index (D5). Done when
      `docs/governance/README.md` lists both policies, each policy's `part_of`
      resolves to it, `docs/README.md` links it, and the proof's gate no longer
      reports `docs_readme_missing` — `f9c0ef8c`, with `mise run quick` passing
      653 tests on it.

## 2. Verify

- [x] 2.1 Run governance, `ruff`, `ruff format --check` and
      `openspec validate --all --strict` on the final planning head — on
      `09047b81`: `mise run quick` passed 653 tests in 42.41 s, governance
      exited 0 with every file matching Prettier, and OpenSpec passed 10 of 10.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it — receipt `review-rev1.txt` at
      `d7502d74`; it answered `approve-with-minor` and its six findings are
      answered in `d7502d74`.
- [x] 2.3 Run `mise run check` under one host ticket on the head this record
      closes, then archive and prove the archive head — the check ran on
      `d7502d74`: ticket queued 13:39:12, admitted 13:58:24, released 14:04:59,
      3169 passed with 5 skipped and 112 deselected in 197.81 s, branch coverage
      94.15% under a passing policy, `dependencies:check` rc=0.
