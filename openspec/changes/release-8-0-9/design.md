# Design

## Context

`v8.0.8` is `120d8f6b`; `dev` is `cc3ce763`, 20 commits and three archived
Changes later. Nothing under `src/` changed in the range, so the release record
and the close supply refresh are the substance.

| Pin                   | Now      | Take                              | Source                     | Ships                      |
| --------------------- | -------- | --------------------------------- | -------------------------- | -------------------------- |
| `cyclopts`            | 5.7.5    | 5.7.6 (released 12-13T16:41Z)     | `pyproject.toml [project]` | yes, frozen into the asset |
| renovatebot/renovate  | 45.32.1  | 45.32.4                           | `mise vars.renovate_image` | no, config checks only     |
| cpython-3.14.11 build | 20261208 | 20261211 (published 12-11T16:06Z) | `mise.lock`                | yes, the interpreter       |

## Goals / Non-Goals

**Goals:** a release that takes exactly the moves the age admits, records what
the three Changes changed, and proves the payload like every release before it.

**Non-Goals:** any pin the reader does not admit or that the age holds
(`prettier` 3.10.3, `jdx/mise-action` 5.6.1, Renovate 45.32.5 and the rest of the
seven held rows); `HengYangDS/ethos`, which moves by its own rule; Python 3.15,
outside the declared range.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7 and 8.0.8 did the same: the release head reads the supply, takes what the
age admits, and records the reading, so the tag names a tree whose pins are all
within the age rule.

### D2. The interpreter build moves through `mise lock`

`mise.lock` carries one URL and checksum per declared platform, so the build
label cannot be edited by hand without inventing checksums. `mise lock`
regenerates all four from the release's own assets, and the lock's provenance
stays `github-attestations`.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
asset as the predecessor of the new one. It runs locally against the downloaded
8.0.8 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every
move, so the offline check reads a tree that already holds the versions it names.

## Risks / Trade-offs

- [the interpreter build fails on one platform] → `mise lock` fails rather than
  writing a partial entry, and the GitLab acceptance jobs run on Linux while the
  macOS job runs on the guest, so both are exercised before publication.
- [a held version is taken by mistake] → the reader is the only statement of the
  age, and its reading is recorded and re-read before the archive.
