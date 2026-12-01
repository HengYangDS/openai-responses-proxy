## Context

See [proposal.md](proposal.md). The publication command tree already owns the provider adapters (`publish` writes a
Release, `observe` reads hosted identity and CI evidence) and the read-only dual-Forge verifier. Each observer
declares its Forge's required tag jobs once (`DEFAULT_REQUIRED_JOBS`) and checks them, but only after both Releases
exist, inside `verify`. No tracked command selects the signed bundle of a tag run or refuses to publish before that
Forge's tag CI has passed; the maintainer scripts outside the repository did both.

Facts this design rests on, read from the repository on 2026-12-01:

- A GitHub tag push runs, in `.github/workflows/verify.yml`, the jobs `python-matrix`, `commit-admission`,
  `tag-metadata`, `native-assets`, `native-linux`, `native-linux-lifecycle` and `release-assets`. `release-assets`
  needs every other one, so its success means the whole tag run succeeded. It uploads the signed bundle as the
  artifact `release-assets` with `retention-days: 7`. `published-release-compatibility` runs only on the `release`
  event, after a Release exists, so it cannot gate publication.
- A GitLab tag pipeline runs `commit-admission-accepted` and `verify-release-tag`; the GitLab observer requires the
  pipeline to have succeeded and `verify-release-tag` among its jobs.
- No CI job runs the GitLab publisher (`.gitlab-ci.yml`, `.config/ci` and `.github` searched for `publication
gitlab`, `publication both` and `job-token`).
- Commit `ca4a2ea0` (2026-08-21) removed a separate release workflow whose GitHub publisher polled for the Verify run
  (`wait_for_verify`); `test_publish_owns_download_validation_creation_and_byte_parity` still asserts that the
  publisher has no such wait.

## Goals / Non-Goals

**Goals:**

- A Release exists on a Forge only for a tag whose tag CI on that Forge passed on the exact release commit.
- The maintainer obtains the one signed bundle from the repository's own command, verified before use.
- One definition of each Forge's required tag jobs serves verification and publication.

**Non-Goals:**

- Change CI workflows, bundle assembly or signing, or the installer.
- Capture installed-state evidence: `install --json` and `status --json` already report it.
- Pin the CA store's contents in a test: the exact `certifi` pin owns them. The GitHub advisory GHSA-6q48-6c7w-9gw2
  affects `certifi` before 2026.10.18 and the pin is 2026.11.20.
- Decide where a maintainer keeps the GitLab credential.

## Decisions

### D1. Each publisher checks its own Forge's tag CI before any write

GitHub publication checks the tag's Verify run through the GitHub observer after the local and remote tag identity
checks and before it reads or creates a Release. GitLab publication checks the tag's pipeline after it has verified
the local bundle, which reads nothing remote, and before its first request about the Release or a package file. A
refusal names the Forge and the unmet condition.

Each observer exposes one function that reads the tag's CI records and applies the checks that `normalize` already
applies: GitHub selects the one Verify `push` run of the tag at the commit, completed and successful, with every
declared required job successful; GitLab selects the one pipeline of the tag at the commit, successful, without YAML
errors, with every declared required job successful and not allowed to fail, and also requires the GitLab tag to name
the commit. `normalize` and the gate call the same check, so the declared jobs and the identity rules have one owner.

The check reads once. A running or missing run fails, and the maintainer runs the command again later; nothing
waits, which keeps what `ca4a2ea0` decided.

Alternatives rejected:

- One composition command that checks both Forges and then publishes to both. A provider command used for one-sided
  publication would bypass the check.
- Requiring every job of the run instead of the declared ones. On GitHub the declared `Release assets` job already
  implies every other tag job; a second list would be a second definition.

### D2. Each Forge is read through the credential its publisher already uses

GitHub publication reads through `gh`, as it already does for the tag and the Release. GitLab publication reads the
tag, the pipeline and its jobs through its own HTTP transport with the declared credential kind, not through `glab`,
so one publication uses one GitLab credential. The GitLab observer's selection therefore takes its two readers (one
object, one list of items) as arguments: verification passes its `glab` readers and publication passes its HTTP
readers. The publisher's reader returns one page of up to 100 items; a tag at one commit has a handful of pipelines
and jobs.

A credential that GitLab does not allow to read pipelines fails with the HTTP status and bounded detail, as every
other refused GitLab request does. Publication from inside the tag pipeline would observe that pipeline still
running, so publication runs after it ends; no CI job publishes to GitLab today.

### D3. GitLab publication takes the release commit

`gitlab` gains `--commit-oid`, as `github` and `both` already have, and `both` passes the same value to both. The
GitLab check binds the tag pipeline and the GitLab tag to it.

### D4. `bundle` exposes only a verified bundle

`python -m tools.release.publication bundle --repository <owner/name> --tag v<VERSION> --commit-oid <oid> --output
<directory>` refuses an existing output path. It selects the tag run through the same GitHub check as D1, downloads
the run's `release-assets` artifact with `gh run download` into a temporary directory beside the output, verifies the
signed set with `RELEASE_ASSET_TRUST`, and then renames it to the output path. Any failure leaves no output
directory. Publication verifies the bundle again before it writes, so a bundle placed by other means is still
checked.

The command lives with the GitHub observer: it only reads a hosted run. Its output is the input of `github`,
`gitlab` and `both`. Letting a publisher fetch the bundle itself was rejected: GitLab publication would then depend
on GitHub, which DR-0004 rejects, and each Forge would download the bundle again.

### D5. The maintainer sequence is written down once

Forge operations gains the sequence after a tag is published: `bundle` into `build/artifacts/<version>-<commit>`
within seven days of the tag run, `both` (or one provider command for one-sided publication), `verify`, then
`openai-responses-proxy install` and `status --json`. It states that the GitLab private token goes into the
publisher's environment for that one command and is not written to a file.

## Risks / Trade-offs

- The artifact expires seven days after the tag run. A later publication needs the tag run's jobs to be run again;
  the tag and the commit stay unchanged.
- The GitLab publisher's one-page read could miss a pipeline beyond the hundredth for one tag at one commit; that
  case fails closed as missing.
- Publication now depends on reading hosted CI. A Forge outage that blocks those reads blocks that Forge's
  publication; the other Forge can still publish one-sidedly.

## Migration Plan

None for users. The next release uses these commands; its first run is the real-world acceptance, after the owner
agrees to that release. The outside scripts are retired once this Change is on both Forges' `dev`.
