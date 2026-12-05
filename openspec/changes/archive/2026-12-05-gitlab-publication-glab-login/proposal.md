## Why

GitLab publication requires the maintainer to place
`OPENAI_RESPONSES_PROXY_GITLAB_PRIVATE_TOKEN` in the environment of the one
publishing command, although the host already holds a working GitLab login
through `glab`. One host then carries two GitLab credential routes, and the
release runbook reads a secret out of a person's shell instead of the
credential store that `glab` already owns.

## What Changes

- The publication composition root accepts a third GitLab credential kind,
  `glab`, beside `job-token` and `private-token`. It reads the login that
  `glab` holds for the host of `--gitlab-api-base`, through glab's documented
  `glab auth status --hostname <host> --show-token`, and sends it as
  `Authorization: Bearer`, which GitLab documents for personal, project and
  group access tokens and for OAuth tokens.
- A host without that login fails with one message naming `glab auth login`;
  the kind never falls through to `CI_JOB_TOKEN` or the private-token
  variable.
- `docs/operations/forge-operations.md` publishes with
  `--gitlab-credential-kind glab` and states when each kind applies;
  `CHANGELOG.md` records the change under Unreleased.
- No interface is removed and nothing breaks.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the requirement "GitLab publication preserves
  credential semantics" gains the `glab` kind, its source and its header.

## Impact

`tools/release/publication/gitlab/publish.py`,
`tools/release/publication/__main__.py`, the publication tests,
`docs/operations/forge-operations.md` and `CHANGELOG.md`.

- **Local proof, hosted CI, publication, installation and runtime:** this
  Change changes only the maintainer's publication credential route. GitLab
  CI cannot publish with a job token while its tag pipeline is still running,
  and that path is unchanged; no release is made; no installed product
  changes.
- **Non-goals:** changing the GitLab API transport, its restartable
  publication or its trust checks; changing GitHub publication; holding
  glab's OAuth refresh; storing a token in the repository, a file or an
  argument.
