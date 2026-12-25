---
subject: openai-responses-proxy:forge-operations
role: how-to
state: canonical
relations:
  part_of: ../README.md
---

# Forge Operations

Local Git is the product-object authority. GitHub is the repository's declared
publication peer; it is not a mirror source for local Git.

## Authority model

```mermaid
flowchart LR
    L["Signed local Git objects"] --> GH["GitHub"]
    GH --> A["Read-only exact-object audit"]
```

| Plane             | Owns                                                                                                                  |
| ----------------- | --------------------------------------------------------------------------------------------------------------------- |
| Local             | Commit and tag objects, source proof, install, runtime proof                                                          |
| Native builders   | One admitted asset pair for each [supported platform](../governance/release-and-change-policy.md#supported-platforms) |
| Product assembler | Complete platform inventory, one checksum manifest, one product signature                                             |
| GitHub            | Peer-local review and tag verification, transport authentication, Release projection                                  |
| Audit             | Read-only comparison after publication                                                                                |

The commit and annotated tag are signed once locally. The public signing key and
product email must be accepted by the declared peer. The SSH key or token used to
push is transport authentication, and it never changes a Git object. The peer
supplies its own allowed-signers trust input. Product source contains no personal
key, private credential, local checkout path, or Forge token.

## Branches

ETHOS owns branch publication. [`.ethos/release.toml`](../../.ethos/release.toml)
declares the publication peers and the protected `main` and `dev` refs.
Accepted `dev`, release `main`, and `proposal/*` are the only branch
publication sources; `candidate/*` and `work/*` remain local. Each
`ethos publish --ref` request verifies one exact local object, binds live
observations of the selected peers into one immutable request, and updates
each peer by exact compare-and-swap.

Normal publication is fast-forward or idempotent: each peer ref is created,
advanced, or already current. A non-fast-forward replacement requires native
history-repair evidence, and publication never creates or rewrites an object.
Each peer is observed, updated, and attested independently. ETHOS never claims
cross-peer atomicity: a rejected or unavailable peer yields an attested
`partial` or `unknown` result.

A landed Work Lane reaches the peer in this order:

1. Publish `refs/heads/proposal/<lane>` and open a GitHub pull request from it
   to `dev`.
2. Wait for that pull request's `Admission` check from
   [Branch admission](../../.github/workflows/admission.yml). The protected
   `dev` and `main` reject a commit without it (`GH006`), so a `dev`
   publication before this step ends `partial`.
3. Advance local `dev` and `main` with `ethos land --closeout` on the accepted
   root, then publish `refs/heads/dev` and `refs/heads/main` as separate
   requests.
4. Retire the absorbed proposal.
5. Read the peer's CI run for every ref published in step 3. The landing is
   complete only when those runs have passed; a published ref alone is
   publication, not hosted acceptance.

```bash
ethos publish --ref refs/heads/proposal/<lane> --probe-remote --expect-head <head> --json
ethos publish --ref refs/heads/dev --probe-remote --expect-head <head> --json
ethos publish --ref refs/heads/main --probe-remote --expect-head <head> --json
ethos publish --retire --ref refs/heads/proposal/<lane> --probe-remote --expect-head <head> --json
ethos publish --receipt <path> --receipt-sha256 <digest> --apply --authorize --expect-head <head> --json
```

Each request reports an immutable receipt; apply it with the `--receipt` form
exactly as ETHOS reports it. `--peer <id>` selects the declared peer; a
selected-peer result does not claim that any other peer received the object.

### Hosted commit trust

The declared peer needs an operator-managed `ETHOS_COMMIT_ALLOWED_SIGNERS`
variable containing the complete public SSH allowed-signers file, including
principal, key and line boundaries. GitHub supplies it as an Actions variable. It
is public trust material, never a private key.

The CUE-owned commit-admission job rejects an absent, empty or whitespace-only
input before installing tools or the ETHOS release. That check proves only input
presence. The pinned ETHOS release's `hook bind-trust` and `hook commit-range`
then validate and use the external trust against the exact introduced Git objects;
product source must not nominate its own trusted key. After provisioning, read
back the peer's variable and compare its complete bytes with the approved public
source. A successful local signature check does not prove that
hosted binding or branch admission.

## Tags and releases

ETHOS owns the local annotated release tag and its publication, exactly as it
owns [branch publication](#branches). Tag creation and tag publication are two
separate commands with separate evidence. Validate the release commit before the
tag exists, then create it, then publish it:

```bash
mise exec --locked -- uv run --locked --no-sync \
  python -m tools.release.metadata --prepare-release
ethos land --release --expect-head <accepted-head> --release-head <main-head> \
  --apply --authorize --root <accepted-root> --json
ethos publish --ref refs/tags/v<VERSION> --probe-remote --expect-head <head> --json
ethos publish --receipt <path> --receipt-sha256 <digest> --apply --authorize \
  --expect-head <head> --json
```

`python -m tools.release.metadata --prepare-release` validates the release
commit while its tag is still absent, so a malformed Changelog, `VERSION`, or
package identity fails before any tag object exists. `ethos land --release`
then selects the exact accepted source, creates the signed annotated tag once,
and checks the accepted and release/tag refs in one native Git transaction. It
uses the committed `VERSION` as the native release identity, which names the
tag, and a malformed or conflicting value fails closed; it takes no tag
argument, so the name is never passed beside the release. `ethos publish --ref` then verifies that exact
tag object and projects it to each selected peer by explicit compare-and-swap.
Repeat `--peer <id>` to select only some declared peers; an existing remote tag
with the same OID is idempotent, and a different OID fails closed.

Current runner placement may make one Forge the physical execution host for
some native builds, but it does not make that Forge a product authority.
Publication is a separate product operation, not a second provider-specific
workflow. A publisher accepts only the complete pre-signed bundle and cannot
build assets or regenerate its checksum inventory or signature.

### Publication ownership

[`tools/release/publication`](../../tools/release/publication/) owns the command
tree for publishing, verification, and published-predecessor discovery. Each
Forge has its own semantic subpackage: `publish` owns remote release writes;
`observe` owns read-only hosted identity and CI evidence. The verifier composes
those observations without granting installation authority.

[`tools/forge`](../../tools/forge/) owns the read-only parity audit; ETHOS owns
branch and tag publication. Release identity, tag
trust, construction, and signing belong to
[`tools/release`](../../tools/release/); publishers only consume the resulting
immutable bundle. These are different responsibilities, not alternative
publication implementations.

Publication success covers both the verified bundle and its user-facing Release
links. GitHub publication compares every asset's name and digest with the
requested bundle, independent of ordering and server-assigned fields. It reads
the persisted Release after asset verification and creation or a concurrent
creation conflict; a POST acknowledgement alone is not publication evidence.
An existing mismatched Release fails without rewriting its metadata.

The read-only verifier accepts an explicit `--git-url` value. It is a fetchable
Git URL, not a checkout-local remote name: verification runs in an isolated bare repository that reads none
of the caller's Git configuration, neither the system or global file nor the
checkout's own, and no `GIT_*` variable; `immutable_remote_proof_environment` in
[`tools/git_environment.py`](../../tools/git_environment.py) builds that
environment. No credential helper answers there and Git asks nothing on the
terminal, so the URL must fetch without one, such as a public HTTP or HTTPS
URL, or an SSH URL that the caller's `ssh` authenticates through
`~/.ssh/config` or its agent: `GIT_SSH_COMMAND`, `GIT_SSH` and
`core.sshCommand` do not apply. A URL that needs a credential helper fails with
the provider's `remote_git_evidence_invalid` reason, which `--json` prints; a
missing anchor, a tag that is not annotated and a signature that the anchor does
not verify give the same reason. The peer is verified against the product trust
anchor bytes; provider-specific account email or transport credentials create no
different release identity. `verify` reads no token variable: it reads GitHub
through the host's `gh` login and fetches the tag over its Git URL.

Example:

```bash
mise exec --locked -- uv run --locked --no-sync python -m tools.release.publication verify \
  --tag "v$VERSION" \
  --git-url "$GITHUB_GIT_URL" \
  --repository "$GITHUB_REPOSITORY" \
  --anchor "$PRODUCT_TAG_ALLOWED_SIGNERS" \
  --json
```

The command emits stable provider-scoped reasons such as
`github.remote_git_evidence_invalid` and `github.hosted_evidence_invalid`
without exposing a credential or transport error body.

### From a published tag to an installed release

A maintainer publishes a release after the peer has the tag, within seven
days of the GitHub tag run, which keeps the signed bundle that long as its
`release-assets` artifact. Every step is a repository command. First take the
bundle; `bundle` refuses until the tag's Verify run on the commit has passed its
required jobs, and it creates the output directory only for a bundle whose
signed checksum set verifies against `RELEASE_ASSET_TRUST`:

```bash
mise exec --locked -- uv run --locked --no-sync python -m tools.release.publication bundle \
  --repository "$GITHUB_REPOSITORY" \
  --tag "v$VERSION" \
  --commit-oid "$RELEASE_COMMIT_OID" \
  --output "build/artifacts/$VERSION-${RELEASE_COMMIT_OID:0:8}"
```

Then publish that bundle with the `github` command. It first requires the
peer's tag CI to have passed its required jobs on the commit and writes nothing
otherwise; a CI that is still running is refused, not awaited. Publication is
complete only when `verify`, above, exits 0, printing
`publication proof: VERIFIED`, or a JSON document whose `"verified"` is `true` with `--json`. Read the
Release back with `verify`, then install the platform asset as the
[README](../../README.md#install) describes and read
`openai-responses-proxy status --json`.

Keep the downloaded bundle until the Release holds it. Running the tag run's
jobs again after the artifact has expired would rebuild the native assets too,
and their bytes would differ from a Release that already holds the first ones;
once the Release holds the bundle, take it from that Release instead.

Publish the bundle:

```bash
mise exec --locked -- uv run --locked --no-sync python -m tools.release.publication github \
  --repository "$GITHUB_REPOSITORY" \
  --tag "v$VERSION" \
  --commit-oid "$RELEASE_COMMIT_OID" \
  --assets "$RELEASE_BUNDLE" \
  --workspace "$RELEASE_WORKSPACE"
```

`--workspace` must be a new or empty directory: the publisher downloads the
published assets into it to compare their bytes, so a reused one is refused
rather than merged with earlier files.

Two protected execution inputs carry trust. `github` reads
`OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST`, the product tag trust anchor that
`$PRODUCT_TAG_ALLOWED_SIGNERS` names for `verify`; `github` and `bundle` read
`RELEASE_ASSET_TRUST`, the value of the public variable
`OPENAI_RESPONSES_PROXY_RELEASE_ASSET_TRUST` described below. Each carries the
allowed-signers text itself, not the path of a file that holds it: the command
writes the value to an allowed-signers file of its own, so a path is refused as
`GitHub release tag signature is invalid` or as
`release asset signature is invalid`. `verify` takes its anchor the other way:
`--anchor` names a regular allowed-signers file, not a symlink. The tag anchor
and the release-asset anchor are different files, and a command that reads one
refuses the other's text; the installer's `--trust-anchor` takes the
release-asset anchor. The token is never written to a file or passed as an
argument.

The GitHub workflows read one release secret,
`CODEX_RESPONSES_PROXY_RELEASE_ASSET_SIGNING_KEY`: the signing key, under its
original secret name. The public variable
`OPENAI_RESPONSES_PROXY_RELEASE_ASSET_TRUST` is the trust anchor for a release
and for its published predecessor.

## Historical macOS override records

Current native lifecycle acceptance snapshots the exact registered labels,
launchd override entries, and plist hashes before and after successful and
interrupted isolated installations. Equality proves that current lifecycle code
does not add host residue and that the canonical service remains unchanged.

Older versions may have left enabled override records for already-absent,
suffix-qualified test services. The public `launchctl` interface can list these
persisted overrides but does not provide an exact-label removal operation.
Ordinary uninstall therefore does not guess, prefix-match, or edit launchd's
root-owned private database. Historical override removal is explicit host
maintenance: an administrator must review the exact label list, prove that each
label has no registration, plist, or owned process, preserve the canonical
label, and verify the complete before/after projection. This maintenance does
not add compatibility logic to the product.

## Read-only parity audit

```bash
mise exec --locked -- uv run --locked --no-sync python -m tools.forge.audit \
  --commit-anchor "$PRODUCT_COMMIT_ALLOWED_SIGNERS" \
  --author-email "$PRODUCT_EMAIL" \
  --tag-anchor "$PRODUCT_TAG_ALLOWED_SIGNERS" \
  --peer github \
  --json
```

Each `--peer` names one configured Git remote, not a Forge type. Omit the option
for local-only verification; an unselected peer is not contacted. Persistent branch roles come from the original `ethos lane status` projection,
not a second parser or a retired workspace declaration. The audit runs its Git subprocesses with
`isolated_repository_environment` in [`tools/git_environment.py`](../../tools/git_environment.py):
no inherited `GIT_*` variable reaches them, so a Git hook's `GIT_DIR` cannot redirect them, and
`GIT_SSH_COMMAND`, `GIT_SSH` and `GIT_TERMINAL_PROMPT` do not apply; global and system Git
configuration is disabled while a `core.sshCommand` in the checkout's own configuration still
applies. An SSH peer authenticates through `~/.ssh/config` or its agent.

| Compared          | Required result                                        |
| ----------------- | ------------------------------------------------------ |
| Persistent refs   | One exact commit OID locally and on the peer           |
| Product commit    | Expected email and trusted signature                   |
| Release tags      | Same annotated tag names and object OIDs               |
| Tag targets       | Same peeled commit and tree OIDs                       |
| Tag signatures    | Trusted against the supplied product anchor            |
| Residual branches | None outside the declared persistent roles at closeout |

Equal trees, equal messages, or a shared history suffix do not establish parity.
An active work or proposal branch remains visible as unfinished housekeeping;
the audit never deletes it. Forge Release records, platform assets and their
downloaded bytes are separate publication-verification responsibilities, not
claims made by this Git-object audit.

## Runners

A runner belongs to one `Forge × repository × platform × executor × purpose`
boundary. Tags describe capability, jobs prove the actual platform, and release
privileges remain separate from ordinary verification. Missing runner capacity
is an infrastructure fact, never permission to weaken product gates.

GitHub cancels a hosted job that no runner acquires. Such a job runs no step,
ends about 15 minutes after it was created (the interval observed; it is not a
documented limit, nor the job's `timeout-minutes`, which counts only time
spent running), and its check run carries the annotation "The job was not
acquired by Runner of type hosted even after multiple attempts"; `macos-latest`
jobs have met it under GitHub's macOS arm64 capacity constraints. The
cancellation is no verdict on the change, but `Branch proof` then fails and
keeps `Admission` from passing. When every other failed or cancelled job of
the attempt is such an unacquired job, the owner's standing agreement of
2026-12-24, given for a landing and its publications until they are done,
lets the guide rerun them with `gh run rerun <run> --failed` without asking
again for each rerun: report the run and each rerun to the owner and leave at
least 30 minutes between reruns. `gh run rerun <run> --failed` also reruns
cancelled jobs and their dependents, and `Admission` is read again; a rerun
can meet the same limit. A job that a runner took, one with steps, is a
verdict whether it failed or was cancelled by its own `timeout-minutes`, and
so is a run that a person cancelled; a verdict ends the reruns, and none of
these is a reason to bypass `Admission`.
