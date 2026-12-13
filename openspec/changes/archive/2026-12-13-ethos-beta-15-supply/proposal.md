# Proposal

## Why

ETHOS 0.2.0-beta.15 is the newest ETHOS release: signed tag `d0f16e5c9` at
commit `9eab17bf2`, GitHub release 2026-12-13T02:51:56Z, read through
`gh release view` at 2026-12-13T03:58Z. This repository still pins
0.2.0-beta.14.

The repository declares a 24-hour release age (`minimum_release_age` in
`.config/mise/config.toml`), and Renovate's 30-minute buffer would admit this
release at 2026-12-14T03:21:56Z. The owner waived the age for this one pin on
2026-12-13 (「今天升吧」); design D1 records the waiver and its scope. Nothing
in the tree changes the declared age.

beta.15 reports three breaking removals, and only one of them reaches a
tracked carrier here (design D3, D4):

- `ethos land --release` no longer accepts `--tag`, and the release name always
  derives from the committed version.
- `governance_context.agent_guidance.sources[].sections` is gone; a reader role
  carries the whole page it reads, bound by its digest, with `nonblank_lines`.
- The docs registry drops `unindexed_plans` and the docs gate its
  `plan-discoverability` dimension.

## What Changes

- `.config/mise/config.toml`: the ETHOS pin moves to `0.2.0-beta.15`, written by
  beta.15's `ethos lane repair-paradigm --pin`, and `mise.lock` records
  beta.15's platform entries.
- `docs/operations/forge-operations.md`: the release command no longer passes
  `--tag`; the tag is derived from `VERSION` and verified from the tag itself.
- `tools/release/metadata.py`: the operations reader refuses a `--tag` mention
  beside `ethos land --release`, so this drift cannot return silently.
- `AGENTS.md`: the paradigm's opening paragraph, if `repair-paradigm --pin`
  reports that obligation.
- `CHANGELOG.md`: `## [Unreleased]` records the move and the releases still
  younger than the age.
- The close supply refresh: the reading, its declared moves, and the locks that
  the age admits today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change moves a pin, a lock, one operational document and one
check, so its `.openspec.yaml` sets `skip_specs`.

## Impact

No source, command, workflow shape or release asset changes. Lanes and proofs
in every worktree of this repository run beta.15 from the moment the lock
lands, and hosted commit admission runs it once that lock is published. A local
proof is not hosted CI, and neither is a publication or installation of this
product. Out of scope: the shared lane driver's release step
(`lane-land.zsh`), which belongs to the workstation-notes repository and was
routed to its owner on 2026-12-13 — repaired the same day at `77df790`, so it
passes no tag now, as `design.md` D5's correction records — and every beta.15
obligation that this repository does not report.
