# Design

## Context

`VERSION` owns release identity and `tools.release.metadata` binds a tag to the
head it names. Both Forges hold `dev` and `main` at `b5647271`, which carries
two unreleased fixes; `v8.0.3` names `ebe03ddd` and is immutable. The supply
policy asks every change to refresh the supply at its close, a release
included: read every declared pin and move it to its newest stable release past
the 24-hour age plus Renovate's 30-minute buffer.

The reading on 2026-12-07 covered 46 declared pins from `pyproject.toml`,
`package.json`, `.config/mise/config.toml`, `.config/ci/graph/toolchains.cue`
and `.config/ci/peers/gitlab/pipeline.cue`, which supplies the uv image digest.
One pin moves: the Renovate image admits 45.16.0, and every release after it —
45.16.1, 45.16.2, 45.16.3, 45.17.0 and 45.17.1 — is younger than the age. The
reading compares stable releases only, so it leaves the ETHOS pre-release pin to
the rule that owns it.

## Goals / Non-Goals

**Goals:** publish one release that carries both fixes and the refreshed pin,
with the same immutable bundle on both Forges and a verified publication.

**Non-Goals:** changing the payload's shape, the command line, client
addressing or the supported platforms; installing the release on this host.

## Decisions

### D1. A patch

No entry in Unreleased or in the supply reading breaks client addressing, the
command line and its JSON output, the installed payload's format or the
supported platforms, and 8.0.2 and 8.0.3 set the precedent for a repair as a
patch. Cost if wrong: a release named below the weight of its change; the owner
can still say so before the tag exists.

### D2. The reading is taken once, from the declarations

The pins are read from the working tree rather than from a list kept beside it,
so the release moves exactly what the repository declares. A pin whose newest
release is younger than the age stays where it is and is named in the Changelog,
so the next reading finds the same answer instead of a silent skip.

### D3. Publication order is the module's, not a script's

The release record lands first; then `land --release --tag` binds the tag to
the accepted head, the tag is published to each Forge, the bundle is built from
that head with `tools.release.publication bundle`, both Releases are created
from it with `both --gitlab-credential-kind glab`, and `verify --json` reads both
Forges' Releases back. Each step is previewed and applied on its own receipt.

## Risks / Trade-offs

- The tag names the release commit and cannot be moved once published. A defect
  found after publication is repaired in a later release, as 8.0.3's `glab`
  kind was.
- The two Forges publish independently; the module's `verify` is what proves
  they carry the same six asset digests, and a single-Forge result is a partial
  publication, not a success.
