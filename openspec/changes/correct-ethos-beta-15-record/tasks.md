# Tasks

## 1. Correct the record

- [x] 1.1 Mark `design.md` D5's claim superseded in the archived Change. Done
      when the sentence that says the driver still passes `--tag` stands beside
      a dated note naming `77df790`, its date and the test that pins the new
      form, and the rest of D5 is unchanged. Both hold in `91ca9f54`: the
      paragraph stands, and a quoted note below it dates the supersession,
      names the commit and the test, and says the step passes no tag.
- [x] 1.2 Correct the same Change's `proposal.md` out-of-scope paragraph the
      same way. Done when it no longer states that the driver passes `--tag`,
      and the note names the commit. `91ca9f54` keeps the routing sentence and
      adds, in place, that it was repaired the same day at `77df790`, pointing
      at D5's correction.

## 2. Verify

- [x] 2.1 Run the repository's governance and specification gates on the final
      head. Done when `.venv/bin/python -m tools.quality.governance`, the
      lane's locked `ruff` and `openspec validate --all --strict` each exit 0
      and the receipts are named here. On `2bcad6dc`: governance `ok: true`,
      ruff "All checks passed!", `openspec validate --all --strict` 10 passed
      and 0 failed.
- [x] 2.2 Run `mise run check` on the head this record closes, under one host
      ticket. Done when it exits 0 and this task names its head and counts.
      The archived head's full proof is the land gate; its attestation goes to
      the pull request and the ledger rather than to a task here. Head
      `2bcad6dc`: the four `nox -s full` sessions — governance and quality
      outside the ticket, tests and coverage under it — plus
      `mise run environment` and `dependencies:check` each exited 0; tests
      3169 passed, 5 skipped, 112 deselected in 204.13s. Ticket
      `check-correction`, queue 16:55:10 CST, admission 16:56:11, release
      17:03:06.
- [x] 2.3 State why no independent code review is required. Done when this
      task records that the Change changes no code: the shared rule asks for
      one independent review of a Change that changes code, and this one
      changes two documents. The whole range is three Markdown files under
      `openspec/changes/`; `code_edit` resolves them to their document carrier
      class, so the archive's review gate has nothing to require.
