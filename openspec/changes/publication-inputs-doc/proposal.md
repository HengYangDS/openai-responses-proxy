# Proposal

## Why

Publishing 8.0.4 on 2026-12-07 was refused twice on inputs that
[Forge operations](../../../docs/operations/forge-operations.md) leaves the
maintainer to guess, and each was answered only by reading the code after the
refusal.

- `both` refused with "GitHub release tag signature is invalid" while
  `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` named an allowed-signers file. The
  publication commands read that variable, and `RELEASE_ASSET_TRUST`, as the
  allowed-signers text itself and write it to a temporary file of their own,
  while `verify` takes its two anchors as paths. The guide calls both variables
  "protected execution inputs" and stops there.
- `verify` reported `gitlab.remote_git_evidence_invalid` for a GitLab HTTP URL
  that the checkout fetches through a credential helper set in its own
  repository configuration. The guide says each tag is fetched "with the
  caller's Git transport", but the isolated repository reads no Git
  configuration at all, system, global or repository, and Git never prompts in
  it. Only a URL that fetches without a credential helper works there: a public
  HTTPS URL, or an SSH URL that the caller's own `ssh` authenticates.

Every change also refreshes the supply at its close. The reading on 2026-12-07
moves the Renovate image, and the uv lock now admits `virtualenv` 21.16.0,
which had already passed the release age when 8.0.4's refresh ran and which
that refresh did not take.

## What Changes

- The guide states that the two trust variables carry the allowed-signers text,
  not a path, set against `verify`'s anchors, which are paths.
- The guide states that `verify`'s isolated repository reads no Git
  configuration, so each Git URL must fetch without a credential helper.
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
