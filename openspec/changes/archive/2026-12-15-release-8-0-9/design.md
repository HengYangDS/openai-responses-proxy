# Design

## Context

`v8.0.8` is `120d8f6b`; `dev` is `cc3ce763`, 20 commits and three archived
Changes later. Nothing under `src/` changed in the range, so the release record
and the close supply refresh are the substance.

| Pin                   | Now      | Take                               | Source                     | Ships                      |
| --------------------- | -------- | ---------------------------------- | -------------------------- | -------------------------- |
| `cyclopts`            | 5.7.5    | 5.7.6 (released 2026-12-13T16:41Z) | `pyproject.toml [project]` | yes, frozen into the asset |
| renovatebot/renovate  | 45.32.1  | 45.32.4                            | `mise vars.renovate_image` | no, config checks only     |
| cpython-3.14.11 build | 20261208 | 20261211 (published 12-11T16:06Z)  | `mise.lock`                | yes, the interpreter       |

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
regenerates all five from the release's own assets, and the lock's provenance
stays `github-attestations`.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
asset as the predecessor of the new one. It runs locally against the downloaded
8.0.8 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every
move, so the offline check reads a tree that already holds the versions it names.

## Review

One fresh session that had not seen the Change read `v8.0.8..HEAD` and
returned `changes-required` with two Important, one Minor and one Nit.

- **Important — the payload delta omitted `cyclopts` 5.7.6.** The proposal and
  the changelog said the payload differed from 8.0.8's only by `filelock` 4.5.3
  and `VERSION`, while `cyclopts` is a runtime import frozen into the asset, as
  the same Change's table says. Both now name `cyclopts` 5.7.6.
- **Important — the held list was incomplete and named a stale Renovate.**
  The changelog listed three of the seven held rows and called Renovate 45.32.5.
  It now names every row the recorded reading holds at 2026-12-15T01:03:02Z:
  `filelock` 4.6.1, `pyyaml` 6.0.5, `prettier` 3.10.3, Renovate 45.35.2,
  `jdx/mise-action` 5.6.1, Mise 2026.12.8 and `HengYangDS/ethos`.
- **Minor — two tasks cited `5ec5fb66` for a changelog heading and a metadata
  run that needed the restored `## [Unreleased]`.** The heading came back in
  `a07a31fe`; the tasks now say so, and the proposal describes the final tree.
- **Nit — task indentation and the platform count.** Prettier rewrote the
  indentation; D2 now says five platforms, which `mise.lock` carries.

## Risks / Trade-offs

- [the interpreter build fails on one platform] → `mise lock` fails rather than
  writing a partial entry, and the GitLab acceptance jobs run on Linux while the
  macOS job runs on the guest, so both are exercised before publication.
- [a held version is taken by mistake] → the reader is the only statement of the
  age, and its reading is recorded and re-read before the archive.
