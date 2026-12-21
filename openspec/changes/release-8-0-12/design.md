# Design

## Context

`v8.0.11` is `82c6bf72`; `dev` is `6b498dd9`. Thirteen archived Changes landed
since the tag:

- `audit-fixes`, `renovate-policy-shape` (2026-12-17);
- `encrypted-agent-degradation`, `lifecycle-error-boundary`, `fail-closed-proofs`
  (2026-12-18);
- `positive-contracts`, `transaction-recovery-state-machine` (2026-12-19);
- `protocol-correctness`, `relay-robustness-observability`,
  `release-event-contract`, `serving-runtime-hardening`, `supply-ci-engineering`
  (2026-12-20);
- `review-cadence` (2026-12-21).

`CHANGELOG.md` holds their reader-facing record under `## [8.0.12] - 2026-12-21`.
The supply reading of 2026-12-21T01:00:50Z reports 0 moves due and 7 held: uv
0.14.0, CUE 0.18.1, Renovate 45.44.5, Mise 2026.12.14, Node 26.15.1,
`jdx/mise-action` 5.6.2 and `HengYangDS/ethos`. The mixed release contract and
the other Changes since `release-8-0-11` are unchanged.

## Goals / Non-Goals

**Goals:** a release that publishes what the thirteen Changes delivered, takes
exactly the moves the age admits (none now), records the reading, and proves the
payload like every release before it.

**Non-Goals:** the seven held rows; `HengYangDS/ethos`, which moves by its own
rule; upgrading the proxy installed on this host, which the owner authorized
separately.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7 to 8.0.11 did the same: the release head reads the supply, takes what the
age admits, and records the reading, so the tag names a tree whose pins are all
within the age rule.

### D2. No pin moves

The reading of 2026-12-21T01:00:50Z reports no move due. `uv lock --upgrade` and
`npm update --package-lock-only` moved no lock entry, so the refresh changes only
the reading's time.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
8.0.11 asset as the predecessor of the new one. It runs locally against the
downloaded 8.0.11 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every
move, so the offline check reads a tree that already holds the versions it names.
The reading is re-read before each landing, because a release the age admits
between two landings is a move the next head must take.

### D5. GitHub is the only Forge

The repository declares GitHub as its one peer, so the tag goes to GitHub alone,
the Release is created by the `github` command, and `verify` reads it back
through `--git-url`, `--repository` and `--anchor`.

### D6. The tag precedes the archive, so the Change lands twice

The release policy orders a release Change: the review is answered, the release
record is committed, the signed tag is created and published, the Release is
created from the one verified bundle and read back, the publication tasks are
ticked from that evidence, and only then the Change archives and its archived
head is proven. `ethos land --release` tags the accepted head, so the release
record lands on `dev` first with tasks 3.1 and 3.2 open, and the ticks and the
archive land second.

### D7. The ETHOS full proof is each landing's gate, not a task

The policy has a Change run `governance` and the ETHOS full proof, and not also
`full`, so this Change runs no `mise run check`. Each landing's proof is a
lifecycle precondition: its Attestation goes to the pull request and the ledger,
never to a task, because a task ticked after the proof would be a head that the
proof does not cover.

## Risks / Trade-offs

- [a held version is taken by mistake] → the reader is the only statement of
  the age, and its reading is recorded and re-read before each landing.
- [the payload differs from 8.0.11 in ways the changelog missed] → the changelog
  entries are written from each Change's own proposal, and the review reads
  them against the diff since `v8.0.11`.
- [two landings cost a second proof and a second pull request] → accepted: the
  second landing carries only `tasks.md` and the archive's renames.
