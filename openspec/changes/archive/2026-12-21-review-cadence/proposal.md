# Proposal

## Why

The whole-repository review of 2026-12-17 (ponytail audit plus open-code-review)
produced the findings that became plan P0–P7. That plan's end state E7 names a
review cadence that is repeatable and whose output is stored under
`build/evidence/`. The storage half already has an owner: the "Whole-repository
review output" row of `docs/governance/evidence-policy.md`, added by
`supply-ci-engineering`. The repeatable half lives only in local evidence and
session notes: which two tools run, with which arguments, where the output goes,
and what happens to each finding.

`CONTRIBUTING.md` states the review checklist for one Change, not this
whole-repository review. The owner asked for the note.

## What Changes

- `CONTRIBUTING.md` gains a short "Whole-repository review" section: when a
  review runs, the two tools and the command for the scan, where the output is
  stored, and how each finding is answered in a Change.
- Close supply refresh, as the release-and-change policy requires of every
  Change: `uv.lock` moves `argcomplete` 3.9.1 to 3.9.3 and
  `docs/evidence/supply-reading.json` is rewritten.

Not breaking. Out of scope: a scheduled task, a hook or a check, a new ledger
of past reviews, and any change to the independent review each code Change gets.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; this Change states a contributor
practice and changes no specification requirement.

## Impact

`CONTRIBUTING.md`, `uv.lock` and `docs/evidence/supply-reading.json`. No
product code, test or configuration change.
