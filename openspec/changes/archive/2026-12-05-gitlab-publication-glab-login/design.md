## Context

See [proposal.md](proposal.md#why) for the motivation. The current state that
shapes the design:

- `tools/release/publication/gitlab/publish.py` owns `CredentialKind`
  (`job-token`, `private-token`) and maps each to one header
  (`JOB-TOKEN`, `PRIVATE-TOKEN`). Every GitLab request goes through one
  `_request` function that takes the token and the kind, and no request is
  sent with an empty token.
- `tools/release/publication/__main__.py` resolves the token from
  `CI_JOB_TOKEN` or the product-scoped private-token variable, and stops when
  the token or the asset trust is absent.
- On this host `glab` 1.135.0 holds a login for `192.168.64.101:18086`, the
  GitLab instance of the `gitlab` remote, and stores it in the operating
  system keyring. `glab auth status --hostname <host> --show-token` prints one
  `Token` line whose value is the login, whether glab keeps it in its
  configuration or in the keyring; without `--show-token` the value is masked.

## Goals / Non-Goals

- **Goal:** one declared credential kind that publishes with the host's glab
  login, so the runbook holds no secret of its own.
- **Goal:** keep the existing kinds and their headers exactly as they are.
- **Non-goal:** changing the transport, the restartability rules or the trust
  inputs of the adapter; those stay as the requirements state them.

## Decisions

### D1. A third kind, `glab`, sending `Authorization: Bearer`

`CredentialKind` gains `GLAB = "glab"`, and the header table maps it to
`Authorization: Bearer <token>`.

GitLab documents that personal, project and group access tokens are accepted
in either `PRIVATE-TOKEN` or an OAuth-compliant `Authorization: Bearer`
header, and OAuth-token requests use the Bearer header (GitLab REST
authentication documentation, read while designing this Change). One header
therefore serves every token shape `glab` may hold, which matters because the
same login may be a personal access token or glab's OAuth token.

Alternatives considered:

- _Replicate glab's own choice between `PRIVATE-TOKEN` and Bearer by token
  prefix._ Rejected: it duplicates glab's policy in this repository, and the
  Bearer header is documented to work for the personal access token too.
- _Send every request through `glab api` so glab owns the credential
  completely, as `gh` does for GitHub._ Rejected for this Change: the adapter
  distinguishes a missing release (HTTP 404, an idempotent verification
  result) from a failure by status code, and a `glab api` transport would make
  it parse glab's human error output for that code or re-encode the binary
  package upload; neither is needed to change where the credential comes
  from.

### D2. The kind reads glab's login for the API base's host

`__main__.py` derives the host from `--gitlab-api-base` (its netloc, such as
`192.168.64.101:18086`) and runs
`glab auth status --hostname <host> --show-token` once per publication,
through an absolute path resolved with `hosted.executable`, with no shell.

The resolver reads the login glab names for that host, from either printed
shape: `Token found in <source>: <value>`, whatever source glab names (its
configuration, the operating system keyring or another store it supports), and
`Token: <value>`. A nonzero exit, a line without a value, a masked value or an
empty value raises the adapter's own error, whose message names
`glab auth login`.

Two further cases fail closed instead of guessing:

- glab prints `Token is from environment variable <NAME>` when an exported
  variable overrides its stored login. The `glab` kind reads only the stored
  login, so publication stops with a message naming that variable: the
  maintainer either unsets it or selects `private-token`.
- The host is taken from the URL's hostname and port, never from userinfo, and
  no part of the API base is printed. A base below a path prefix (an instance
  under a relative URL root) is refused with a message naming the prefix,
  because glab keys logins by host and the host alone would not identify that
  instance; such a host publishes with `private-token`.

The call has a 30-second deadline and closed standard input, so a prompt or a
hang fails closed; a host without glab at all is told to install it and run
`glab auth login`.

Alternative considered: `glab config get token --host <host>`. Rejected
because it reads the plain configuration only, while this host and glab's
documented secure default store the login in the operating system keyring;
`auth status --show-token` is the documented surface that shows the login
whatever its storage, and it validates the login in the same call.

### D3. No kind falls through to another source

The existing rule stays: `job-token` reads `CI_JOB_TOKEN`, `private-token`
reads the product-scoped variable, and `glab` reads glab's login. The
resolver is chosen by the declared kind alone; an exported `CI_JOB_TOKEN` or
private-token variable neither replaces nor backs up the `glab` login.

The command layer keeps one mapping from each variable-reading kind to its
variable. The mapping is total by construction over those kinds: a kind added
to `CredentialKind` without an entry fails closed at that lookup, before any
request, rather than sending an empty or another kind's token.

### D4. The kind lives with the header table it feeds

The new kind, its header and the login resolver stay in
`tools/release/publication/gitlab/publish.py`, beside `CredentialKind` and
`_authentication_header`, because they are one invariant: the kind names the
source and the header it requires. The CLI layer only selects the kind and
calls the resolver; it does not parse glab output.

## Risks / Trade-offs

- **An expired OAuth login.** glab's OAuth access token is valid for two
  hours; a stored token may have expired when publication runs. → The
  publication stops on GitLab's 401 with the provider's message, the adapter
  is restartable by requirement, and the message names `glab auth login`, so a
  refreshed login publishes the same bundle without duplicate remote state.
- **glab's output changes shape.** A future glab may print the token line
  differently. → The parser reads only the line beginning with `Token` and
  fails closed (an error, never a request with an empty token); the tests pin
  both storage shapes and the not-logged-in case.
- **The token passes through this process's memory.** The `private-token`
  kind already did that; the difference is the source. → The token is never
  written to a file, an argument, an error or a diagnostic; only the header
  carries it.

## Migration Plan

The change adds a kind and changes no default: `--gitlab-credential-kind`
still requires one declared value. The release runbook switches to
`--gitlab-credential-kind glab` in the same Change, and `private-token`
stays available for a host that holds no glab login. No hosted pipeline reads
the new kind, so no CI configuration changes and no release is made.
