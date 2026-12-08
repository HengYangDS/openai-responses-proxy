# Design

## Context

The repository pins ETHOS 0.2.0-beta.13 in `.config/mise/config.toml`, and its
Git-common runtime selection followed that pin until this lane selected
beta.14. Supply readings report ETHOS as `no stable release read`, because
ETHOS publishes only pre-releases; the GitHub release record gives beta.14's
publication time, 2026-12-07T06:06:01Z. The reading at 2026-12-08T17:44:08Z
admitted Renovate 45.20.1 (published 2026-12-07T16:15:49Z); after that move,
the reading at 17:45:47Z reports no admissible move and holds ty 1.3.0,
`jdx/mise-action` 5.6.0, Python 3.14.11 and every Renovate release after 45.20.1
through 45.22.0.

## Goals / Non-Goals

**Goals:** the accepted pin, the Mise lock and the Git-common selection name
beta.14; beta.14's paradigm reports no obligation for this repository; the
close refresh leaves no admissible move.

**Non-Goals:** no change to the release age or the refresh rule, no move of an
input still inside the age, and no adoption of beta.14 features that this
repository does not use, such as the release rehearsal table.

## Decisions

### D1. Select the runtime in the lane, then let the release write its own pin

ETHOS's documented upgrade selects a successor with
`ethos hook install --runtime <absolute-runtime-path> --reason <text> --root <lane>`,
which writes a successor receipt to the Git-common store, and then runs
`ethos lane repair-paradigm --pin` from that release, whose patch changes only
the pin line. `mise lock` then records the release's platform entries. The
alternative, editing the pin by hand, skips the release's own check that a pin
moves up only. The selection is Git-common: the root checkout and every lane
run beta.14 from the moment it is made, which is why the scheduled refresh at
08:17 CST follows this Change rather than running beside it.

### D2. Take the one reported obligation in the same Change

beta.14 reports `agents-entry` for this repository and nothing else. The
paragraph is the paradigm's text; deriving it rather than rewording it keeps
one source. The obligation reads the opening, the text before the first
level-two heading, so the paragraph goes after the repository's own first
paragraph and before `## Canonical Surfaces`, and the repository's sections
stay as they are.

### D3. Refresh the supply at the close, as every Change does

The dependency policy moves every declared input to its newest release past
the age before the archive. Renovate 45.20.1 moves by its index digest
`sha256:8c90c1ab…`, read with `docker buildx imagetools inspect`. In the lane,
`mise exec --locked -- uv lock --upgrade` and
`mise exec --locked -- npm update --package-lock-only` changed neither lock.
The reading is taken again immediately before the archive, and a release that
has passed the age by then moves first, with its lock and Changelog line: ty
1.3.0 passes at 2026-12-08T22:04:53Z, `jdx/mise-action` 5.6.0 at 23:59:13Z and
Renovate 45.20.2 at 2026-12-09T00:15:14Z.

### D4. Read where beta.14's breaking changes and observer meet this repository

- Python: ETHOS's own distribution now requires 3.14, but it runs from its own
  runtime, and beta.14's notes state that the repositories it manages keep
  their declared versions.
- Tags: `ethos land --release` now derives `v<VERSION>`. Every release tag here
  has that form, `.ethos/release.toml` declares `v*`, and
  `docs/operations/forge-operations.md` passes that same tag. A routine landing
  moves `main` with `ethos land --closeout`, which promotes through the
  accepted branch and derives no tag.
- Observer: `tools/quality/python.py` names `ethos.domain.quality.nox` and the
  pytest plugin `ethos.surface.pytest.plugin`; both modules are present in
  beta.14's installed runtime, read on 2026-12-09.

## Risks / Trade-offs

- [beta.14 reports a gate gap that beta.13 did not] → the lane's full proof
  runs under beta.14 before the landing; ETHOS's release notes record that no
  governed tree it proved reported a gap its accepted runtime did not.
- [the lane does not land before the scheduled refresh fires at 08:17 CST] →
  the lane's holder postpones that task before it fires, so it does not run
  under a selection whose pin has not landed.
- [rollback] → `ethos hook install --runtime` with the beta.13 runtime and a
  revert of this Change restore the previous selection and pin.
