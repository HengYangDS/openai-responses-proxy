# Tasks

## 1. Correct the record

- [ ] 1.1 Mark `design.md` D5's claim superseded in the archived Change. Done
      when the sentence that says the driver still passes `--tag` stands beside
      a dated note naming `77df790`, its date and the test that pins the new
      form, and the rest of D5 is unchanged.
- [ ] 1.2 Correct the same Change's `proposal.md` out-of-scope paragraph the
      same way. Done when it no longer states that the driver passes `--tag`,
      and the note names the commit.

## 2. Verify

- [ ] 2.1 Run the repository's governance and specification gates on the final
      head. Done when `.venv/bin/python -m tools.quality.governance`, the
      lane's locked `ruff` and `openspec validate --all --strict` each exit 0
      and the receipts are named here.
- [ ] 2.2 Run `mise run check` on the head this record closes, under one host
      ticket. Done when it exits 0 and this task names its head and counts.
      The archived head's full proof is the land gate; its attestation goes to
      the pull request and the ledger rather than to a task here.
- [ ] 2.3 State why no independent code review is required. Done when this
      task records that the Change changes no code: the shared rule asks for
      one independent review of a Change that changes code, and this one
      changes two documents.
