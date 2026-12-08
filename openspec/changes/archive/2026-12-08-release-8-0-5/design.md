# Design

## Context

`v8.0.4` is tagged at `bfae6e92`; `dev` has carried thirty commits since and no
`src/` line differs from that tag. Two supply moves landed today (Mise 2026.12.4
and Renovate 45.16.3), the release's own reading admits Renovate 45.17.1, and
Mise 2026.12.5 is published but still inside the repository's 24-hour-30-minute
age until 2026-12-08T11:53:31Z.

## Goals / Non-Goals

**Goals:** 8.0.5 records what `dev` carries, with its payload identical to
8.0.4 apart from `VERSION`, and both Forges hold the same signed tag and
release assets.

**Non-Goals:** carrying the Mise 2026.12.5 move in this release (its age has not
passed), and changing any behaviour the earlier Changes did not state.

## Decisions

### D1. Release now, move Mise 2026.12.5 afterwards as its own Change

The age is a rule about what a release may pin, so the release cannot carry
2026.12.5. The guest already runs it; the pin move is a small Change once
11:53:31Z has passed, and it does not change the payload either.

### D2. The payload is 8.0.4's, so the predecessor admission is the compatibility proof

No `src/` line, product command or packaged file changed since `v8.0.4`; only
the two CI workflows' Mise pins and the repository's own rule text did, and
neither ships. The predecessor fixture admits 8.0.4's published asset and
proves the transition; the full proof runs on the archived head with the new
`VERSION`.

### D3. One bundle, published to both Forges

`bundle` produces the signed asset set; `both --gitlab-credential-kind glab`
creates each Forge's Release from it; `verify --json` must report
`"verified":true` and `"tree_equal":true`.

## Risks / Trade-offs

- [a release whose payload equals 8.0.4's is judged redundant] → the
  repository's rule history, the guide and the pins are what 8.0.5 records; the
  owner asked for it.
- [the tag run's compatibility jobs depend on the published 8.0.4 asset] →
  that asset is published and verified, and the predecessor admission exercises
  it locally before the tag exists.
