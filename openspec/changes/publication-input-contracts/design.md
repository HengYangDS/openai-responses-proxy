# Design

## Context

Five commands in `tools/release/publication` read operator inputs: `bundle`, `github`, `gitlab`, `both` and
`verify`. Each adapter validates its own inputs, but the checks were written as one combined condition and the
address a GitLab root is completed from had no single owner: `gitlab.publish` built URLs on the base as given,
`gitlab.observe` built its own, and `glab` logins resolved the host a third way.

## Goals / Non-Goals

**Goals**

- One owner for the GitLab API address's accepted forms, used by publication and observation alike.
- Every refused input names itself at the point it is read.
- `both` touches neither Forge until both peers' inputs and the GitLab credential are known usable.

**Non-goals**

- Changing the accepted forms of any other flag.
- Making a reused workspace work; the adapters download into it and compare, so a fresh directory stays required.
- Any change to tag-run CI checks, asset signing or publication topology.

## Decisions

### D1 — the GitLab API root has one owner

`gitlab.observe.api_root()` accepts the instance origin, completing it to `/api/v4`, or a path already ending in
`/api/v4`; it refuses a foreign path, a non-HTTP scheme, embedded credentials, an address with no host or an
invalid port, and a query or fragment. It returns the exact root every request is built on. `tag_pipeline`,
`collect` and `publish` all call it; `publish` also uses its result, so no URL is ever built on the raw flag.
`_api_host`, which names the host `glab` keys a login by, derives that host from the completed root and adds one
refusal of its own: a relative-URL installation, because `glab` keys a login by host alone and would otherwise send
that host's token to a different API root.

Alternatives considered: appending `/api/v4` to whatever path is given (wrong for a relative-URL installation,
which is `/gitlab/api/v4`); refusing every base without the suffix (rejects the address a reader copies). Both
were dropped for those reasons.

### D2 — one preflight per provider, called by `both` first

`github.preflight` and `gitlab.preflight` hold the pure input checks each adapter already performed, and name the
condition that failed. `publish` in each module calls its own preflight, so there is one owner per rule; `both`
calls both preflights and reads the GitLab credential and release trust before the first publish. `_gitlab_inputs`
reads them and names each one that is missing by the variable that supplies it; `_gitlab_publish` publishes with
inputs already read. The `gitlab` command reads its inputs and calls `_gitlab_publish`; `both` calls it with the
inputs its preflight phase read, so the credential is read once and never travels as a command-line argument.

Alternatives considered: leaving `both` to publish each peer and aggregate failures, which is what produced a
half-published run; documenting the workspace rule without checking it, which leaves the failure where it was.
Both were dropped.

### D3 — the two anchors are named as two

`install` takes the release-asset anchor; the tag anchor verifies a release tag. Neither document states that
today, so the README's single `--trust-anchor` paragraph reads as the tag anchor at `~/.ssh/allowed_signers`. The
documents gain one sentence each, and no code changes: the installer's refusal is already correct.

### D4 — answers to the independent review

An independent review of the first implementation found two defects and five smaller gaps; each is answered in
code or in this design.

- **An address with no host or an invalid port passed `api_root`.** `both` then published GitHub and failed GitLab
  on `http.client.InvalidURL`, which is not an `OSError`, so the run was half published again. `api_root` now
  refuses both before any request, and `_api_host` derives its host from `api_root`'s result, so the two cannot
  disagree. As a consequence `glab_login` refuses an address that carries credentials instead of reading a login
  for its bare host: publication refuses that address anyway, and reading a credential for it first served nothing.
- **The pre-read credential was a command-line option.** `cyclopts` projects every keyword of a command, so the
  `credential` and `trust` parameters added to `_gitlab` became `gitlab --credential` and `--trust`. They moved to
  `_gitlab_publish`, which no command exposes; a test passes each option to `gitlab` and requires a refusal.
- **Smaller gaps.** `gitlab.preflight`'s tag, commit, project and asset-directory refusals, the fragment case and a
  symlinked GitHub workspace gained tests. A missing GitLab credential or trust names its variable, and both are
  named when both are missing. The unreachable fallback message in `both` is gone. The `both` tests use the
  job-token kind, so no test starts the real `glab`. The proposal no longer claims that `verify` names a refused
  address: `verify` reports a fixed, secret-free reason for every hosted-evidence failure, and that contract stays.

## Risks / Trade-offs

- **A preflight drifts from its publisher.** Each preflight is called by its own `publish`, so a condition added to
  one and not the other shows up as a test failure of the publisher's own refusal path, not as a bypass.
- **A stricter address rule rejects a working setup.** Only the origin and a path ending in `/api/v4` were ever
  accepted by the API; any other path was answered by the sign-in page. The change replaces that with a refusal at
  read time.
