# Design

## Context

The release age is 24 hours plus Renovate's 30-minute buffer, and `mise run
supply` reads every declared pin from the file that owns it. Its reading of
2026-12-14T09:05:59Z reported two moves due and five held across 48 rows.

| Pin                  | Now     | Admissible                       | Source                     | Ships                             |
| -------------------- | ------- | -------------------------------- | -------------------------- | --------------------------------- |
| filelock             | 4.5.2   | 4.5.3 (released 12-13T04:21Z)    | `pyproject.toml [project]` | yes, frozen into the native asset |
| renovatebot/renovate | 45.30.9 | 45.32.1 (45.32.3, 45.32.5 young) | `mise vars.renovate_image` | no, config checks only            |

## Goals / Non-Goals

**Goals:** take exactly what the reader admits, leave the reading recorded, and
keep the tree's own check green.

**Non-Goals:** `cyclopts` 5.7.6, `prettier` 3.10.3, `jdx/mise-action` 5.6.1 and
Renovate 45.32.5, which the age has not admitted; `HengYangDS/ethos`, which
moves by its own rule; any pin the reading does not name.

## Decisions

### D1. Move only what the reader admits

The reader is the one statement of the age rule. A move it does not report is
not taken, so a version that is one hour young does not enter the tree on a
judgement call.

### D2. The image digest comes from the registry

The image pin carries a digest, so the tag alone is not a pin. `ghcr.io`'s
manifest for `45.32.1` reports
`sha256:6206ab2067630d1fbdc74234b56835fe22d95b1dd59383eced8bfd4e7b218516`;
the next reading resolves the tag again and would report a drift.

### D3. The reading is rewritten after the moves

`mise run supply:write` writes `docs/evidence/supply-reading.json`, which
`release-governance` names and the offline check reads: an absent, older or
foreign reading fails. The Change therefore ends with that write, not with a
hand-edited file.

### D4. uv's lock refreshes under the age

`filelock` is a runtime dependency; `mise run fix` refreshes the lock under the
same 24-hour window in `.config/mise/uv.toml`. Whatever that refresh admits is
recorded by D3; anything it does not stays where it is.

## Risks / Trade-offs

- [a lock refresh admits a package younger than the window] → `.config/mise/uv.toml`
  sets `exclude-newer`, and the reading records the lock's own rows.
- [the registry reports a digest for a moved tag] → a tag that moves is a new
  tag in practice; the reading's digest row reports any drift at the next read.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered `changes-required`: one Important finding, two Minor and one Nit,
each answered.

1. The new image had never been pulled or exercised, and the dependency tasks
   run it with `--pull=never`, so the next `dependencies:check` would have
   failed on a missing image. The image was pulled by digest
   `sha256:6206ab20…8516`, and `dependencies:check` (config validated) and
   `dependencies:inspect` (extract finished in 600 ms) both passed on it
   offline; task 1.2 records that.
2. The held Renovate release was named 45.32.3 while the reading's newest is
   45.32.5, released 2026-12-14T01:51:41Z. The proposal, the table and the
   changelog name 45.32.5, with 45.32.3 beside it where the order matters.
3. The changelog's "still younger" list named two of the four non-ETHOS pins the
   reading holds. It names all four: `cyclopts` 5.7.6, `prettier` 3.10.3,
   `jdx/mise-action` 5.6.1 and Renovate 45.32.5.
4. The proposal said `cyclopts` moves "at the next reading"; it is due from
   2026-12-14T17:11Z.
