# Design

## Context

`lock-refresh-at-close`'s close moved the GitLab Mise image, `jdx/mise-action`
and `min_version` to 2026.12.4, and the GitLab macOS job failed in seven seconds
because that job runs outside the image with the runner's own Mise, then
2026.12.3. `mise-min-version-follows-runner` reverted the three pins. The owner
then asked for the runner's Mise to be 2026.12.4; it is this host, its Homebrew
install already reports that release, and the runner's own PATH resolves it.

## Goals / Non-Goals

**Goals:** every job of a pipeline runs Mise 2026.12.4, and the pin states the
runner reading that admits it.

**Non-Goals:** changing the refresh rule, or moving any other tool.

## Decisions

### D1. Move the three pins together again

`min_version`, the GitLab image and `jdx/mise-action` name one release. The
earlier failure came from moving them while a runner trailed, not from the
release itself, so they move together now that the runner leads.

### D2. Read the runner's own release from the runner's own PATH

A job's `mise --version` is what `min_version` is compared with. The reading
reproduces the runner's environment (its PATH begins with `/opt/homebrew/bin`)
in both a login and a non-interactive shell, and gets 2026.12.4; that is the
evidence the Changelog and the config comment cite.

### D3. The dev pipeline is the acceptance for the macOS job

Only a GitLab dev pipeline runs that job, so the landing's own pipeline is what
proves the move; a local gate cannot.

## Risks / Trade-offs

- [a runner is upgraded later or reverted] → the pin names the release every
  runner has now; a later revert would surface the same way, as a version
  refusal in the macOS job.
