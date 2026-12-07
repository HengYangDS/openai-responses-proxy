# Proposal

## Why

Publishing 8.0.4 on 2026-12-07 was refused twice on inputs that the Forge
operations guide, `docs/operations/forge-operations.md`, leaves the maintainer
to guess, and each was answered only by reading the code after the refusal.

- `both` refused with "GitHub release tag signature is invalid" while
  `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` named an allowed-signers file.
  `github` and `both` read that variable, and every command that reads
  `RELEASE_ASSET_TRUST` reads it the same way, as the allowed-signers text
  itself, which the command writes to a temporary file of its own; `verify`
  instead takes its two anchors as paths. The guide calls both variables
  "protected execution inputs" and stops there.
- `verify` reported `gitlab.remote_git_evidence_invalid` for a GitLab HTTP URL
  that the checkout fetches through a credential helper set in its own
  repository configuration. The guide says each tag is fetched "with the
  caller's Git transport", but the isolated repository reads none of the
  caller's Git configuration, neither the system or global file nor the
  checkout's, and Git asks nothing on the terminal there. Only a URL that
  fetches without a credential helper works, such as a public HTTP or HTTPS
  URL, or an SSH URL that the caller's `ssh` authenticates through its own
  configuration or agent; Git's own SSH settings do not apply.

Every change also refreshes the supply at its close. The reading on 2026-12-07
moves the Renovate image, and the uv lock now admits `virtualenv` 21.16.0,
which had already passed the release age when 8.0.4's refresh ran and which
that refresh did not take.

## What Changes

- The guide names which commands read each trust variable and states that both
  carry the allowed-signers text, not a path, set against `verify`'s anchors,
  which are paths.
- The guide states that `verify`'s isolated repository reads none of the
  caller's Git configuration, so each Git URL must fetch without a credential
  helper, and names what else gives the same failure reason.
- The local dependency-policy tasks move to Renovate 45.16.1, and the uv lock
  moves `virtualenv` from 21.15.14 to 21.16.0.
- `## [Unreleased]` records the guide's correction under `### Fixed` and the
  supply moves under `### Changed`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the guide now describes what the publication commands already do, and no
requirement changes.

## Impact

No source under `src/`, command, CI workflow or release asset changes. The
Renovate image serves only the local dependency-policy tasks. `virtualenv` is a
development dependency that Nox uses; no release asset or installed payload
carries it.
