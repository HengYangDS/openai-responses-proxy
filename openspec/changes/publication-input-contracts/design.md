# Design

## Context

Four commands in `tools/release/publication` read operator inputs: `bundle`, `github`, `gitlab`, `both` and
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
`/api/v4`; it refuses a foreign path, a non-HTTP scheme, embedded credentials and a query or fragment. It returns
the exact root every request is built on. `tag_pipeline`, `collect` and `publish` all call it; `publish` also uses
its result, so no URL is ever built on the raw flag. `_api_host` keeps its own refusal for a relative-URL
installation, because `glab` keys a login by host alone and would otherwise send that host's token to a different
API root.

Alternatives considered: appending `/api/v4` to whatever path is given (wrong for a relative-URL installation,
which is `/gitlab/api/v4`); refusing every base without the suffix (rejects the address a reader copies). Both
were dropped for those reasons.

### D2 — one preflight per provider, called by `both` first

`github.preflight` and `gitlab.preflight` hold the pure input checks each adapter already performed, and name the
condition that failed. `publish` in each module calls its own preflight, so there is one owner per rule; `both`
calls both preflights and resolves the GitLab credential before the first publish. The credential resolution moves
into `_gitlab_credentials`, used by both `_gitlab` and `_both`.

Alternatives considered: leaving `both` to publish each peer and aggregate failures, which is what produced a
half-published run; documenting the workspace rule without checking it, which leaves the failure where it was.
Both were dropped.

### D3 — the two anchors are named as two

`install` takes the release-asset anchor; the tag anchor verifies a release tag. Neither document states that
today, so the README's single `--trust-anchor` paragraph reads as the tag anchor at `~/.ssh/allowed_signers`. The
documents gain one sentence each, and no code changes: the installer's refusal is already correct.

## Risks / Trade-offs

- **A preflight drifts from its publisher.** Each preflight is called by its own `publish`, so a condition added to
  one and not the other shows up as a test failure of the publisher's own refusal path, not as a bypass.
- **A stricter address rule rejects a working setup.** Only the origin and a path ending in `/api/v4` were ever
  accepted by the API; any other path was answered by the sign-in page. The change replaces that with a refusal at
  read time.
