# Design

## Context

The reading `build/runtime/work/supply-reading/reading-20261208.json`, taken at
2026-12-08T12:11:06Z, reports three admissible moves and three held releases.
Admitted: Mise 2026.12.5 (published 2026-12-07T11:23:31Z, runner 2026.12.5),
Renovate 45.19.0 (published 2026-12-07T11:35:04Z) and the npm lock's
`brace-expansion` 5.1.2 → 5.1.4. Held: Renovate 45.20.7, ty 1.3.0 and
`jdx/mise-action` 5.6.0. The previous Change, `move-mise-to-2026-12-4`, left
Mise 2026.12.5 held until the age passed, and 8.0.5's entry names it as held.

## Goals / Non-Goals

**Goals:** every CI job runs Mise 2026.12.5, `min_version` names that release,
and the close's own reading reports no admissible move when the Change archives.

**Non-Goals:** changing the release age, the refresh rule, or how the
dependency-policy tasks run; no source or product change.

## Decisions

### D1. Move the image and `min_version` together, and leave the action pin

The image's tag carries the release, `miseVersion` derives from that tag, and
`min_version` is the floor. `jdx/mise-action` itself stays at v5.5.0: its own
5.6.0 was published 2026-12-07T23:29:13Z and is inside the age, and a Mise
release changes neither the action's code nor the image it installs.

### D2. Read every Mise that runs a job before raising the floor

The GitLab macOS job runs in the guest `CI macOS ARM64` with the guest's own
Mise, not the image's. The guest read `2026.12.5 macos-arm64 (2026-12-07)` from
`/opt/homebrew/bin/mise`, and this host's own Mise reads the same, so the floor
does not exceed any Mise that a job or a local task runs. The comment in
`.config/mise/config.toml` names both readings.

### D3. Take all three admissible moves in this Change

The close refresh moves each declared input to its newest release past the age,
and the Change does not archive while its own reading still reports a move.
Renovate 45.19.0 and the lock's `brace-expansion` therefore move here, with
this reading and the gates below as their evidence.

### D4. Pin the registry's index digest, read with the native inspector

`docker buildx imagetools inspect ghcr.io/jdx/mise:2026.12.5-debian` reports
index digest `sha256:4f57f4d4…`, and the same inspection of
`ghcr.io/renovatebot/renovate:45.19.0` reports `sha256:b67ab160…`. The pins
carry those index digests, as every other image pin does, so a same-tag rebuild
cannot slip under a tag.

## Risks / Trade-offs

- [the GitLab macOS job fails if the guest's Mise is reverted] → the guest runs
  2026.12.5 now, and the landing's own dev pipeline runs that job; a refusal
  names the floor it read.
- [a newer Renovate validator rejects the repository's configuration] → the
  governance session runs `dependencies:check` with the pinned image; it fails
  here, not in a later proposal.
- [the npm lock moves something beyond `brace-expansion`] → the lock's own diff
  is read and the reading lists every move.
