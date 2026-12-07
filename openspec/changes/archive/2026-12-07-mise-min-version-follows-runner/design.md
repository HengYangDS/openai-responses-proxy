# Design

## Context

`.config/mise/config.toml` carries one `min_version`, and its comment states the
rule: never above the Mise that a runner runs, which is the release of the
GitLab image in `toolchains.cue`, the release `jdx/mise-action` installs, and
the macOS runner's own. The close of `lock-refresh-at-close` read the image as
the only source and moved all three to 2026.12.4. The macOS runner's own Mise is
2026.12.3 (`mise --version`: `2026.12.3 macos-arm64 (2026-12-04)`, job 93870),
so its job failed before any test ran.

## Goals / Non-Goals

**Goals:** every job of a pipeline runs one Mise again, and the pin states
truthfully which release that is.

**Non-Goals:** upgrading the macOS runner's own Mise, which is an install on
that host, or changing the refresh rule.

## Decisions

### D1. `min_version` follows the runner, never the image

The rule is already written in the file. The close moved `min_version` with the
image because the image was the only source it read; the runner's own release
belongs to that minimum, and until the runner is upgraded it stays 2026.12.3.

### D2. Revert the image and the action too

With `min_version` back at 2026.12.3 the image could stay at 2026.12.4, but then
one pipeline would run two Mises: the Linux, GitHub and macOS jobs would each
report a different `mise --version`, and a tool lock written by one would be
read by the other. The single pin exists to remove that ambiguity, so the whole
move waits for the runner's own upgrade.

### D3. Name the held move where readers will look

The image is a declared pin that has passed the age and is not moving. The
Changelog says so, names the reading that holds it, and names what releases it,
so the next close does not read the pin as merely stale.

## Risks / Trade-offs

- [the macOS runner keeps 2026.12.3 until its owner upgrades it] → the pin stays
  at 2026.12.3, which every runner already has; 2026.12.5 is inside the age
  anyway, so nothing waits on the pin besides the release that is already held.
