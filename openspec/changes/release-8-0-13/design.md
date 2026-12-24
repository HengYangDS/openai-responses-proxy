# Design

## Context

`v8.0.12` is `d5d4b6bd`; `dev` is `61805c08`. Five Changes landed on `dev` since the tag:

- `screen-surface` and `git-environment-isolation` (2026-12-21);
- `ethos-beta-18-pin`, `ethos-beta-18-reported-gaps` (2026-12-22 and 2026-12-23);
- `empty-developer-placeholder-compat` and `ethos-0-2-0` (2026-12-23).

`CHANGELOG.md` holds their reader-facing record under `## [8.0.13] - 2026-12-24`. The supply reading at the release
head reported one move due, `pygments` 2.21.0 to 2.21.1 in `uv.lock`; after the lock refresh it records seven held:
six by the `[hold]` table, and `cyclopts` 5.8.1, whose newer release is still inside the age.

## Goals / Non-Goals

**Goals:** publish what the Changes since 8.0.12 delivered, record the reading, keep the held pins where they are,
and prove the payload like every release before it.

**Non-Goals:** moving the six held pins; upgrading the proxy installed on this host, which follows the release at
the owner's word.

## Decisions

### D1. One Change for the release and its close supply refresh

As for 8.0.7 to 8.0.12: the release head reads the supply, takes what the age admits, and records the reading.

### D2. The one due move is taken at this head

`mise exec --locked -- uv lock --upgrade` moved `pygments` to 2.21.1; `npm update --package-lock-only` moved no
entry. The six held pins stay under `.config/checks/supply/policy.toml`.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires the fixture to admit the published 8.0.12 asset as the predecessor of the new one.
It runs locally against the downloaded 8.0.12 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every move, and the reading is re-read
before each landing, because a release the age admits between two landings is a move the next head must take.

### D5. GitHub is the only Forge, and the tag precedes the archive

The repository declares GitHub as its one peer. The release policy orders a release Change: the review is
answered, the release record is committed, the signed tag is created and published, the Release is created from
the one verified bundle and read back, the publication tasks are ticked from that evidence, and only then the
Change archives and its archived head is proven.

### D6. The ETHOS full proof is each landing's gate, not a task

Each landing's proof is a lifecycle precondition: its Attestation goes to the pull request and the ledger, never to
a task.

## Risks / Trade-offs

- [the changelog misses a Change since 8.0.12] → every archived Change after the tag is listed in Context, and the
  review reads the entries against `git diff v8.0.12..HEAD`.
- [two landings cost a second proof and a second pull request] → accepted: the second landing carries only
  `tasks.md` and the archive.
