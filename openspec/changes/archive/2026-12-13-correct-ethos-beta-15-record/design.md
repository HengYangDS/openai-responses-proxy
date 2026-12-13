# Design

## Context

| What                                     | Where                                                                                                                 | Read how                                         |
| ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| The claim that the driver passes `--tag` | `openspec/changes/archive/2026-12-13-ethos-beta-15-supply/design.md` D5, and its `proposal.md` out-of-scope paragraph | the landed documents at `e22e9b0a`               |
| The driver as it stands                  | `ethos-lane/steps/lane-land.zsh` in `~/projects/agentic-workstation-notes`                                            | the file at `77df790`, read 2026-12-13 16:4x CST |
| The commit that superseded the claim     | `77df790 ethos-lane: the release step lets the committed VERSION name the tag`                                        | `git log -1 --format='%h %ad %s' --date=iso`     |
| The test that pins it                    | `ethos-lane/test_helper_set.py`, `ReleaseStep.test_the_release_step_passes_no_tag`                                    | ran it at 2026-12-13 16:4x CST: 1 passed         |

The driver's release step now builds `land --release --expect-head $head
--release-head $head --root $G --json` and adds `--apply --authorize` on apply.
`$tag` is still a step argument; it checks that the committed `VERSION` names
it, names the output record and is verified afterwards with `git tag -v`. So
`lane.zsh release` passes no tag to the product, which is what beta.15 requires.

## Goals / Non-Goals

**Goals:** leave the landed record true for its next reader, without erasing
what its author believed when they wrote it.

**Non-Goals:** rewriting the archived Change as if the driver had never passed
`--tag`; changing the workstation-notes repository (its repair has landed);
touching any product behaviour, gate or dependency.

## Decisions

**D1 — Supersede in place with a dated note; do not delete the original
sentences.** The sentences record what the author believed and why the fix was
routed to another repository, which is itself a useful fact. A later reader
must be able to see both: the claim, and the commit that made it false. That is
the correction form this workstation uses for another author's passage — quote
it, date the note, name the evidence.

**D2 — Name the evidence exactly.** `77df790`, 2026-12-13 12:51:53 +0800, the
test's full name and that it passes. A correction without checkable evidence
would be a second unaudited claim beside the first.

**D3 — The correction is carried by a Change of its own.** The archive's
committed history stays as it is; this Change is the later record of the
correction, so a reader who wants the whole account can see the order: the
Change landed, its statement was overtaken within the hour, and this Change says
so. Editing the archive silently would have left no such trail.

## Risks / Trade-offs

- **Editing an archived Change's prose can look like rewriting the record.**
  Mitigation: the original sentences stay in place, and the note says which
  sentence is superseded, by what commit, when.
- **The notes repository can move again.** The note is dated and names a
  commit; a later divergence between it and that file is visible rather than
  silent.
