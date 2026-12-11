# Proposal

## Why

The 8.0.6 publication lost three attempts to inputs the commands accept and then refuse somewhere else.

- `both` was given the GitLab instance origin, `http://192.168.64.101:18086`. The adapter appended `/projects/...`
  to it as if that address were the API root. GitLab answered 302 into its sign-in page, the body was HTML, and the
  failure surfaced as `GitLab CI evidence is malformed`: a statement about CI evidence for a wrong address.
- `both` passes its one `--workspace` to both providers, and GitHub's publisher refuses a workspace that already
  holds anything. A reused workspace failed after the run had already published the other peer, leaving one
  Release created and the command half done.
- `install --trust-anchor ~/.ssh/allowed_signers` failed with
  `release signature has no unique authorized principal`, because `README.md` describes one `--trust-anchor` while
  the release tag and the release assets carry two anchors with different principals.

Each is one input whose accepted form is not stated where the input is read, so each fails late with a message that
does not name it.

## What Changes

- GitLab publication and observation accept the instance origin and complete it to `.../api/v4`, accept a base
  whose path already ends in `/api/v4` for a relative-URL installation, and refuse every other form before any
  request. Publication names the accepted forms in its refusal; `verify` keeps its fixed, secret-free reason for
  unusable hosted evidence.
- GitHub and GitLab publication each gain one preflight that names the unusable input. `both` runs both preflights
  and resolves the GitLab credential before it publishes either peer, so a refusal cannot leave one Release
  created.
- `docs/operations/forge-operations.md` states the accepted `--gitlab-api-base` forms, the workspace rule and the
  difference between the two anchors; `README.md` names the anchor `install` takes and what it is not.

**BREAKING**: none. Every form that worked before works unchanged; forms that never worked now fail earlier under
their own name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `release-governance` already states the publication obligations this change serves; no requirement's
obligation changes, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

- **Operators.** A wrong address, a reused workspace or the wrong anchor stops before any Forge write, and the
  message names the input.
- **Commands.** `both`, `github`, `gitlab` and `verify` refuse earlier; the successful path is unchanged.
- **Documents.** `docs/operations/forge-operations.md` and the `README.md` install section.
- **Out of scope.** The tag-run CI checks, release asset signing, publication topology, and either Forge's own API.
