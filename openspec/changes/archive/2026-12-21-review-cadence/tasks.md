# Tasks

## 1. The note

- [x] 1.1 Add the "Whole-repository review" section to `CONTRIBUTING.md` after
      the review checklist (D1–D3). Done when it states the trigger, both tools
      with the `ocr scan` command, the output directory with the evidence policy
      as its owner, and how each finding is answered — `a9597317`, rewrapped in
      `84c3acd`.

## 2. Verify

- [x] 2.1 Run `mise run quick`, `nox -s governance` and
      `openspec validate --all --strict`. Done when all pass — on the planning
      head after `d9c90bc`: `quick` passed 652 tests, 26 deselected, 7 subtests;
      `nox -s governance` passed in 22 s with every file matching Prettier;
      OpenSpec passed 10 of 10.
- [x] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in the section or the
      design. Done when the reviewer reports no unresolved finding — the review
      of `b1c460de..84c3acd` returned `request-changes` with ten findings;
      `5a5a6dc` and `d9c90bc` answer them, and the reviewer re-checked and
      returned `approve-with-minor` with no new Critical or Important issue.

The full proof, the archive and the landing are lifecycle steps this file does
not record as tasks (CONTRIBUTING, "A source-only Change closes in one order").
