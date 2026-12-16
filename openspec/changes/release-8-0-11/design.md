# Design

## Context

`v8.0.10` is `976d479f`; `dev` is `845ea442`, five commits and one archived
Change later. `remove-gitlab-forge` changed the publication tooling, CI and
documentation and set `VERSION` to 8.0.11. Of the files the native asset freezes,
only `VERSION` changed, so this release ships the 8.0.10 payload under a new
version.

| Pin                  | Now       | Take      | Source                       | Ships                  |
| -------------------- | --------- | --------- | ---------------------------- | ---------------------- |
| renovatebot/renovate | 45.35.2   | 45.38.0   | `mise vars.renovate_image`   | no, config checks only |
| jdx/mise             | 2026.12.8 | 2026.12.9 | `toolchains.cue miseVersion` | no, GitHub CI          |

## Goals / Non-Goals

**Goals:** a release that publishes what `remove-gitlab-forge` changed, takes
exactly the moves the age admits, records both, and proves the payload like
every release before it.

**Non-Goals:** the six rows the reader holds; `HengYangDS/ethos`, which moves by
its own rule; upgrading the proxy installed on this host, which is a separate
decision.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7 to 8.0.10 did the same: the release head reads the supply, takes what the
age admits, and records the reading, so the tag names a tree whose pins are all
within the age rule.

### D2. Images are pinned by what the registry resolves

The Renovate image moves by its registry digest,
`sha256:a1ea1f30a26c3d3ae6fdfcaa1698d715a7c6edb11a20da25f72b29ad39475979`, read on
2026-12-16. `toolchains.cue` projects `miseVersion` into
`.github/workflows/verify.yml`, so the workflow moves through
`tools.ci.project --write`, never by hand.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
asset as the predecessor of the new one. It runs locally against the downloaded
8.0.10 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every
move, so the offline check reads a tree that already holds the versions it names.
The reading is re-read before each landing, because a release the age admits
between two landings is a move the next head must take.

### D5. GitHub is the only Forge

`remove-gitlab-forge` left GitHub as the one declared peer, so the tag goes to
GitHub alone, the Release is created by the `github` command, and `verify` reads
it back through `--git-url`, `--repository` and `--anchor`.

### D6. The tag precedes the archive, so the Change lands twice

The release policy orders a release Change: the review is answered, the release
record is committed, the signed tag is created and published, the Release is
created from the one verified bundle and read back, the publication tasks are
ticked from that evidence, and only then the Change archives and its archived
head is proven. `ethos land --release` tags the accepted head, so the release
record lands on `dev` first with tasks 3.1 and 3.2 open, and the ticks and the
archive land second. 8.0.10 ticked its publication tasks and archived before
its tag existed; this Change does not repeat that order, because a tick ahead of
its evidence never admits an archive.

### D7. The ETHOS full proof is each landing's gate, not a task

The policy has a Change run `governance` and the ETHOS full proof, and not also
`full`, so this Change runs no `mise run check`. Each landing's proof is a
lifecycle precondition: its Attestation goes to the pull request and the ledger,
never to a task, because a task ticked after the proof would be a head that the
proof does not cover.

## Risks / Trade-offs

- [a held version is taken by mistake] → the reader is the only statement of the
  age, and its reading is recorded and re-read before each landing.
- [the new CI Mise behaves differently] → the release's own tag run executes on
  it before the Release is created, and `bundle` refuses a tag run that did not
  pass.
- [two landings cost a second proof and a second pull request] → accepted: the
  second landing carries only `tasks.md` and the archive's renames.

## The independent review

One fresh session reviewed the Change at `aaf5feb5` and returned
`changes-required` with seven findings; each is answered here or in the tree.

1. `tasks.md` failed the Markdown formatter: a code span was split across two
   lines. Answered: the task text is rewrapped and `governance` passes on the
   answering head.
2. The Changelog said no file the native asset freezes had changed, but the asset
   freezes `VERSION`. Answered: the sentence names `VERSION` as the one change.
3. Renovate 45.38.0 passed the age one minute after the reading was written.
   Answered: the head takes 45.38.0 by digest, the reading is rewritten, and D4
   re-reads it before each landing.
4. The Non-Goals counted five held rows where the reading holds six. Answered.
5. Task 2.3 ran `mise run check`, which the policy replaces with the ETHOS full
   proof. Answered by D7: the task is gone and the proof gates each landing.
6. The design did not state when the Change archives. Answered by D6.
7. Task 1.4 cited two comparisons that its evidence file did not hold. Answered:
   both comparisons are read again and appended to that file with their time.
