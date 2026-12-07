# Design

## Context

`vars.renovate_image` carries a tag and its index digest, and the
`dependencies:check` and `dependencies:inspect` tasks run that exact image with
`docker --pull=never`. A reading at 2026-12-07T22:00:04Z puts 45.16.3 at
2026-12-06T20:53:44Z, past the 24-hour-30-minute age; the newest release,
45.20.1, is still inside it.

## Goals / Non-Goals

**Goals:** the dependency-policy tasks validate and inspect with 45.16.3, with
the digest that tag resolves to.

**Non-Goals:** changing the release age, the tasks, or what Renovate proposes.

## Decisions

### D1. Move the tag and its digest together

The digest is the pin; the tag is a name. Moving the tag alone would leave the
old digest behind and run the old image under a new name. The digest read for
45.16.3 is `sha256:6c84e7e5…`, the index digest the registry reports.

### D2. Pull the pinned digest before the gates

The tasks run with `--pull=never`, so the gate fails on a missing image rather
than fetching one. The image is pulled once at this Change's own digest, and the
gates then run offline.

### D3. Say in the Changelog which releases remain younger

The Unreleased sentence states the pin and the age boundary. After the move it
names 45.16.3 and says that every later release, through 45.20.1, is younger
than the age.

## Risks / Trade-offs

- [a newer validator rejects the repository's Renovate configuration] → the
  governance gate runs the validator over the configuration and would fail here.
