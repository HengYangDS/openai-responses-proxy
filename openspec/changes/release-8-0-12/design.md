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
The supply reading of 2026-12-21T01:00:50Z reports 0 moves due and 7 held. Six
are held by `.config/checks/supply/policy.toml` `[hold]`: uv 0.14.0, CUE 0.18.1,
Renovate 45.44.0, Mise 2026.12.14, Node 26.15.1 and `jdx/mise-action` 5.6.2. Each
reason says the admitted release moves with the toolchain Change rather than
this Change; the entry was added on 2026-12-18 by the relay Change and its text
still names a relay Change, and the same rule holds at a release Change (the
reason for `jdx/mise` calls it a GitHub Actions pin, though its source is
`toolchains.cue` `miseVersion`). The seventh, `HengYangDS/ethos`, publishes no
stable release.

## Goals / Non-Goals

**Goals:** a release that publishes what the thirteen Changes delivered, records
the reading, keeps the pins the age rule or a declared hold keeps in place, and
proves the payload like every release before it.

**Non-Goals:** moving the six held pins or `HengYangDS/ethos`, which move with a
toolchain Change or their own rule; upgrading the proxy installed on this host,
which the owner authorized separately.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7 to 8.0.11 did the same: the release head reads the supply, takes what the
age admits, and records the reading, so the tag names a tree whose pins are all
within the age rule or a declared hold.

### D2. The reading reports no move due, and six declared holds keep theirs

The reading of 2026-12-21T01:00:50Z reports no move due. `uv lock --upgrade` and
`npm update --package-lock-only` moved no lock entry, so the refresh changes only
the reading's time. The six held pins stay where they are:
`.config/checks/supply/policy.toml` is their owner, and its reason moves them in
a toolchain Change. That file's comment says removing an entry is what lets its
pin move at the next refresh. The release policy's supply section described the
refresh but not `[hold]`; this Change adds one sentence naming the file and its
effect, so the policy states the mechanism the reader implements.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
8.0.11 asset as the predecessor of the new one. It runs locally against the
downloaded 8.0.11 bundle and its signature, with the release-asset anchor. The
only reader of another release's archive is
`tests/release/compatibility/fixtures.admitted_predecessor`, called by
`test_generation.py` and `test_upgrade.py`; the candidate's own archive and the
Release's assets are not another release's archive.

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

- [a held version is taken by mistake] → the reader is the only statement of the
  age and the hold policy, and its reading is recorded and re-read before each
  landing.
- [the payload differs from 8.0.11 in ways the changelog missed] → the changelog
  entries are written from each Change's own proposal, and the review reads
  them against the diff since `v8.0.11`.
- [two landings cost a second proof and a second pull request] → accepted: the
  second landing carries only `tasks.md` and the archive's renames.

## The independent review

One fresh session reviewed the Change at `49e52c44` and returned
`change-required` with eleven findings (four Important, seven Minor). Each is
answered here or in the tree:

1. The proposal said no dependency pin moves, which was false against `v8.0.11`:
   the Changes since the tag moved `cyclopts`, `filelock`, `ruff`, `ty`, the
   release image digest, five uv lock entries and npm's `brace-expansion`.
   Answered: the proposal's Impact and the Changelog's Changed entry name those
   moves and say this Change moves no pin.
2. The design and Changelog described the seven held rows as held by age, but six
   had passed the age and are withheld by `.config/checks/supply/policy.toml`
   `[hold]`, whose reason text was written for the relay Change, and the release
   policy did not describe the hold table. Answered: the design's Context, D2
   and the Changelog name the hold table, its owner and the stale reason; the
   release policy's supply section now names `[hold]`.
3. The Changelog omitted the pin moves the thirteen Changes shipped. Answered:
   the Changed entry lists them.
4. Tasks 1.2 to 2.1 were ticked without a location, time or value for their
   evidence. Answered: each task names its evidence file, reading time or output.
5. The Changelog said `status` and `installed_names` report an `invalid` state;
   `installed_names` returns false. Answered: the entry names `status` for the
   invalid state and `installed_names` for the false answer.
6. "The mixed release contract" in the Context was undefined. Answered: the
   sentence is removed.
7. The closing note cited CONTRIBUTING's source-only Change order for a release
   Change. Answered: it cites the rule that a Change never records its own
   archive as a task, and D6 for the release order.
8. The proposal did not say whether the whole-repository review applies.
   Answered: it says a patch release does not trigger the review.
9. The design did not list every reader of another release's archive.
   Answered: D3 names the predecessor fixture and its two callers.
10. The relay Changelog entry omitted the renamed generic read failure
    `read_error`. Answered: the entry adds it and the `stream_read_error` name it
    reports.
11. The review-cadence Changelog entry attributed the evidence-policy
    `build/evidence` row to review-cadence, though `supply-ci-engineering` added
    it. Answered: the sentence moved to that Change's entry.

On `de83e00b` the same reviewer re-checked the eleven findings and returned
`approve-with-minor`: nine resolved, and three wording corrections remained,
answered as follows:

- Renovate's admitted release is 45.44.0 (45.44.5 is `newest`), and
  `jdx/mise-action` is a GitHub Actions pin while the other five held pins are
  mise-managed. Both are corrected in the Changelog, the proposal and this
  Context.
- `markdown-it-py` comes through `rich` and is bundled into the native asset,
  not through Nox. The Changelog sentence now says so.
- Finding 10's `stream_read_error` does not appear as a literal string because
  `relay/sse.py:399` records the failure as `record_failure(f"stream_{detail}")`
  with `detail = "read_error"`; the name is `stream_read_error` at runtime, so
  the Changelog wording stands.
