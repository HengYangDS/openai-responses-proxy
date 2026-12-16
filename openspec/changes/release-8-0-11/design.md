# Design

## Context

`v8.0.10` is `976d479f`; `dev` is `845ea442`, five commits and one archived
Change later. `remove-gitlab-forge` changed the publication tooling, CI and
documentation and set `VERSION` to 8.0.11; no file under `src/` changed, so this
release ships the 8.0.10 payload under a new version.

| Pin                  | Now       | Take      | Source                            | Ships                  |
| -------------------- | --------- | --------- | --------------------------------- | ---------------------- |
| renovatebot/renovate | 45.35.2   | 45.37.0   | `mise vars.renovate_image`        | no, config checks only |
| jdx/mise             | 2026.12.8 | 2026.12.9 | `toolchains.cue miseVersion`      | no, GitHub CI          |

## Goals / Non-Goals

**Goals:** a release that publishes what `remove-gitlab-forge` changed, takes
exactly the moves the age admits, records both, and proves the payload like
every release before it.

**Non-Goals:** the five rows the reader holds; `HengYangDS/ethos`, which moves by
its own rule; upgrading the proxy installed on this host, which is a separate
decision.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7 to 8.0.10 did the same: the release head reads the supply, takes what the
age admits, and records the reading, so the tag names a tree whose pins are all
within the age rule.

### D2. Images are pinned by what the registry resolves

The Renovate image moves by its registry digest,
`sha256:f9d5b33e15e2fe900d2a1d10bb4d88e969e6c83a00c49157d5795bb2419f32a4`, read on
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

### D5. GitHub is the only Forge

`remove-gitlab-forge` left GitHub as the one declared peer, so the tag goes to
GitHub alone, the Release is created by the `github` command, and `verify` reads
it back through `--git-url`, `--repository` and `--anchor`.

## Risks / Trade-offs

- [a held version is taken by mistake] → the reader is the only statement of the
  age, and its reading is recorded and re-read before the archive.
- [the new CI Mise behaves differently] → the release's own tag run executes on
  it before the Release is created, and `bundle` refuses a tag run that did not
  pass.
