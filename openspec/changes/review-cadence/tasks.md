# Tasks

## 1. The note

- [x] 1.1 Add the "Whole-repository review" section to `CONTRIBUTING.md` after
      the review checklist (D1–D3). Done when it states the trigger, both tools
      with the `ocr scan` command, the output directory with the evidence policy
      as its owner, and how each finding is answered — `a9597317`, rewrapped in
      `84c3acd`.

## 2. Verify

- [ ] 2.1 Run `mise run quick`, `nox -s governance` and
      `openspec validate --all --strict`. Done when all pass.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in the section or the
      design. Done when the reviewer reports no unresolved finding.

The full proof, the archive and the landing are lifecycle steps this file does
not record as tasks (CONTRIBUTING, "A source-only Change closes in one order").
