## Context

See [proposal.md](proposal.md). The publication command tree already owns the provider adapters (`publish` writes a
Release, `observe` reads hosted identity and CI evidence) and the read-only dual-Forge verifier. Each observer
declares its Forge's required tag jobs once (`DEFAULT_REQUIRED_JOBS`) and checks them, but only after both Releases
exist, inside `verify`. No tracked command selects the signed bundle of a tag run or refuses to publish before that
Forge's tag CI has passed; the maintainer scripts outside the repository did both.

Facts this design rests on, read on 2026-12-01:

- A GitHub tag push runs, in `.github/workflows/verify.yml`, the jobs `python-matrix`, `commit-admission`,
  `tag-metadata`, `native-assets`, `native-linux`, `native-linux-lifecycle` and `release-assets`, and also
  `branch-proof`, whose condition is `always()`. `release-assets` needs the first six, not `branch-proof`. It uploads
  the signed bundle as the artifact `release-assets` with `retention-days: 7`. `published-release-compatibility` runs
  only on the `release` and `workflow_dispatch` events, so it cannot gate publication.
- A GitLab tag pipeline runs `commit-admission-accepted` and `verify-release-tag`; the GitLab observer requires the
  pipeline to have succeeded and `verify-release-tag` among its jobs.
- GitLab's pipeline list for the tags `v8.0.1` and `v8.0.0` held one pipeline each, and each list entry carried
  `source: push` (GitLab project 453, read 2026-12-01).
- The 8.0.1 bundle was downloaded with `gh run download <run> --name release-assets --dir <directory>` on 2026-11-29,
  and the six files landed directly in that directory (the local download record of that release).
- No CI job runs the GitLab publisher (`.gitlab-ci.yml`, `.config/ci` and `.github` searched for `publication
gitlab`, `publication both` and `job-token`).
- Commit `ca4a2ea0` (2026-08-21) removed the GitHub publisher's polling wait for the Verify run (`wait_for_verify`)
  and the release workflow's `require-verify` job; that workflow then started only after a successful Verify push
  run. Commit `361dfbe8` (2026-08-22) removed the workflow.
  `test_publish_owns_download_validation_creation_and_byte_parity` still asserts that the publisher has no such
  wait.

## Goals / Non-Goals

**Goals:**

- A Release exists on a Forge only for a tag whose tag CI on that Forge passed on the exact release commit, and it
  carries the tag's version.
- The maintainer obtains the one signed bundle from the repository's own command, verified before use.
- One definition of each Forge's required tag jobs serves verification and publication.

**Non-Goals:**

- Change CI workflows, bundle assembly or signing, or the installer.
- Constrain where a publisher's bundle comes from: any bundle that verifies against the release asset trust and the
  tag's version is accepted, so one Forge can still publish while the other is unavailable (DR-0004).
- Capture installed-state evidence: `install --json` and `status --json` already report it.
- Pin the CA store's contents in a test: the exact `certifi` pin owns them. The GitHub advisory GHSA-6q48-6c7w-9gw2
  affects `certifi` before 2026.10.18 and the pin is 2026.11.20.
- Decide where a maintainer keeps the GitLab credential, or retire the `job-token` credential kind (see D2).

## Decisions

### D1. Each publisher checks its own Forge's tag CI before any write

GitHub publication checks the tag's Verify run through the GitHub observer after the local and remote tag identity
checks and before it reads or creates a Release. GitLab publication checks the tag's pipeline after it has verified
the local bundle, which reads nothing remote, and before its first request about the Release or a package file. A
refusal names the Forge and the unmet condition.

Each observer exposes one function that reads the tag's CI records and applies the checks that `normalize` already
applies: GitHub selects the one Verify `push` run of the tag at the commit, completed with the conclusion `success`
for the whole run, with every declared required job successful; GitLab selects the one `push` pipeline of the tag at
the commit, successful, without YAML errors, with every declared required job successful and not allowed to fail,
and also requires the GitLab tag to name the commit. `normalize` and the gate call the same check, and one helper
checks GitLab's tag record for both, so the declared jobs and the identity rules have one owner. Selecting only
`push` pipelines keeps a pipeline started by hand for the same tag from making the tag's pipeline ambiguous; the
read of 2026-12-01 shows that the list carries the field.

The check reads once. A running or missing run fails, and the maintainer runs the command again later; nothing
waits, which keeps what `ca4a2ea0` decided.

Alternatives rejected:

- One composition command that checks both Forges and then publishes to both. A provider command used for one-sided
  publication would bypass the check.
- Requiring every GitHub job by name instead of the declared ones. The run's own conclusion already covers every job
  of the run; a second list would be a second definition.

### D2. Each Forge is read through the credential its publisher already uses

GitHub publication reads through `gh`, as it already does for the tag and the Release. GitLab publication reads the
tag, the pipeline and its jobs through its own HTTP transport with the declared credential kind, not through `glab`,
so one publication uses one GitLab credential. The GitLab observer's selection therefore takes its two readers (one
object, one list of items) as arguments: verification passes its `glab` readers and publication passes its HTTP
readers. The publisher's reader returns one page of up to 100 items; the measured tags had one pipeline each.

A credential that GitLab does not allow to read pipelines fails with the HTTP status and bounded detail, as every
other refused GitLab request does. The `job-token` kind exists only inside a GitLab CI job, and publication from
inside the tag pipeline would observe that pipeline still running and refuse; no CI job publishes to GitLab today. A
maintainer therefore publishes with `private-token`. Whether `CI_JOB_TOKEN` may read the pipeline API at all was not
measured; it would matter only to a CI publication job, which does not exist.

### D3. GitLab publication takes the release commit

`gitlab` gains `--commit-oid`, as `github` and `both` already have, and `both` passes the same value to both. The
GitLab check binds the tag pipeline and the GitLab tag to it.

### D4. A publisher accepts only a verified bundle of the tag's version

The bundle verifier takes an optional expected version and refuses a signed set of another version. Both publishers
and `bundle` pass the tag's version, so `both --tag v8.0.2` with an 8.0.1 bundle fails before any write instead of
after the Releases exist. The verifier stays the one owner of what a valid bundle is; the artifact command's own
`verify`, which has no tag, does not pass a version.

### D5. `bundle` exposes only a verified bundle

`python -m tools.release.publication bundle --repository <owner/name> --tag v<VERSION> --commit-oid <oid> --output
<directory>` refuses an invalid request, a missing release asset trust and an existing output path, each with its
own message, before any read. It selects the tag run through the same GitHub check as D1, creates the output's parent
directory, downloads the run's `release-assets` artifact with `gh run download` into a temporary directory beside the
output, verifies the signed set against `RELEASE_ASSET_TRUST` and the tag's version, and then renames it to the
output path. A rename would replace an empty directory, so the output path is checked again just before it, and a
path that appeared meanwhile is refused and left as it is. Any failure leaves no output directory.

The command lives with the GitHub observer: it only reads a hosted run. Its output is the input of `github`,
`gitlab` and `both`. Letting a publisher fetch the bundle itself was rejected: GitLab publication would then depend
on GitHub, which DR-0004 rejects, and each Forge would download the bundle again.

### D6. The maintainer sequence is written down once

Forge operations gains the sequence after a tag is published: `bundle` into `build/artifacts/<version>-<commit>`
within seven days of the tag run, `both` (or one provider command for one-sided publication), `verify`, then
`openai-responses-proxy install` and `status --json`. It states that the GitLab private token goes into the
publisher's environment for that one command and is not written to a file, and that the downloaded bundle is kept
until both Forges have published.

## Risks / Trade-offs

- The artifact expires seven days after the tag run. Running the tag run's jobs again would rebuild the native assets
  as well, whose bytes would very likely differ, so a Forge that had already published could no longer match the
  other. The bundle is therefore kept until both Forges have published, and once one Forge has published, its
  Release is the source for the other.
- The GitLab publisher's one-page read could miss a pipeline beyond the hundredth for one tag at one commit; that
  case fails closed as missing or ambiguous.
- Publication now depends on reading hosted CI. A Forge outage that blocks those reads blocks that Forge's
  publication; the other Forge can still publish one-sidedly.

## Migration Plan

None for users. The next release uses these commands; its first run is the real-world acceptance, after the owner
agrees to that release. The outside scripts are retired once this Change is on both Forges' `dev`.
