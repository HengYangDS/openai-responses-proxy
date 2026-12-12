# Design

## Context

Commit admission runs the pinned ETHOS release, which expects three Debian packages beside its
bundled runtime: `git`, `libatomic1` and `openssh-client` (`#EthosRelease.linuxPackages` in
`.config/ci/graph/proof.cue`). Both peers have provided them with two commands: refresh every
package source, then install all three.

| Fact                                               | Value                                                                                                          | How it was read                                                  |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| The failure                                        | `apt-get update` exit 100: `packages.microsoft.com/ubuntu/24.04/prod` `403 Forbidden`, then "no longer signed" | job 150557896799 of run 48950989201, `gh run view --log-failed`  |
| GitHub image of that job                           | `ubuntu-24.04` 20261129.29.1                                                                                   | the same log's "Runner Image" group                              |
| That image's software                              | Git 2.56.1; `openssh-client` 1:9.6p1-3ubuntu13.20; `gcc` and `g++` 13.2.0                                      | runner-images `Ubuntu2404-Readme.md`, read 2026-12-12            |
| Microsoft source from this host, after the failure | HTTP 200                                                                                                       | `curl` of the same `InRelease`, 2026-12-12                       |
| GitLab image                                       | carries Git and `libatomic1`, not `openssh-client`                                                             | the comment on `#commitAdmission` in `peers/gitlab/pipeline.cue` |

The Microsoft source is one of the third-party sources GitHub preinstalls on its image; the job
installs nothing from it. Its answer changed within the hour, so the failure is a property of a
source the job does not need, and a full refresh makes every admission depend on all of them.

## Goals / Non-Goals

**Goals:**

- Commit admission depends on a package source only when one of its prerequisites is missing.
- The packages, their order relative to Mise and trust binding, and the refusal when a package
  cannot be provided stay as they are.
- One owner: the command is defined once in the CUE model and both peers project it.

**Non-Goals:**

- No change to GitLab's Python jobs (`#systemBootstrap`), whose images carry only Debian's own
  sources, or to any job that does not run apt.
- No re-run of the GitHub verdict, and no change to the product, its release or its assets.

## Decisions

**D1 — Install only what dpkg does not report as installed.** The cases, by the image's state
and the sources' availability:

1. All three present, sources reachable: today two network round trips; after, none.
2. All three present, a source failing: today a refusal (this incident); after, none, and the job
   proceeds.
3. Some missing, sources reachable: today and after, refresh and install; after, only the missing
   ones are named.
4. Some missing, a source failing: today and after, the refresh fails and the job stops before
   ETHOS runs.

Only case 2 changes its verdict, and in that case nothing the job uses was unavailable. Case 4
keeps the refusal: a missing prerequisite still cannot be skipped.

Alternatives considered: rerunning the job (forbidden for a runner-taken job); tolerating a failed
refresh (`|| true`), which would also hide case 4 and install from stale lists; refreshing only
Ubuntu's own sources, which binds the model to one image's file layout
(`/etc/apt/sources.list.d/ubuntu.sources`, from runner-images' `configure-apt-sources.sh`) — the
place to add it if case 4 ever occurs with a third-party source; dropping the step, which GitLab's
image cannot (no `openssh-client`); a custom image, which adds a maintained artifact.
`tool-survey` found no installed Skill or CLI that provides operating-system packages conditionally.

**D2 — One command in the shared model, with the privilege prefix as its only parameter.**
`#EthosRelease.#linuxProvide` takes `privilege` and yields the command; GitHub instantiates it with
`sudo ` because its runner user is not root, GitLab with an empty prefix because its image runs as
root. The two projections are then textually the same command apart from that prefix, which the
test checks.

**D3 — The command's form.** It runs under GitHub's `bash -e` and GitLab's `set -eo pipefail`, so
it avoids every construct whose failure those options ignore. It reads each package's status with
`dpkg-query -W -f '${db:Status-Status}'` inside a command substitution, which prints one word and
so cannot be cut by an early-exiting reader under `pipefail`; a package dpkg does not know fails
the query (exit 1, nothing on standard output) and counts as missing, as does one left in
`config-files`. dpkg-query(1) documents the `db:Status-Status` field since dpkg 1.17.11 and the
exit status (Debian bookworm manual, read 2026-12-12); both images carry newer dpkg (Ubuntu 24.04,
and the Debian base of GitLab's Mise image). Missing names collect in the
positional parameters (`set -- "$@" "$package"`), which keeps the package names quoted. The
refresh and the install are separate commands, not an `&&` list, because `-e` does not stop at a
failed command inside such a list. The command prints `present: …` or `installing: …`, so each
run records which case it met.

**D4 — The retention record is a projection of the model.** ETHOS's repository paradigm refuses
a CI step that holds a shell program (`repository_paradigm_inline_shell`) unless
`.config/ci/retained-steps.toml` names it by Forge file, job and the SHA-256 of its parsed text,
with a class (`operating-system-glue` here), owner, reason, platforms and evidence. The record is
generated by `tools.ci.project` from `#RetainedSteps` in `.config/ci/peers/retention.cue`, which
computes each digest with CUE's `crypto/sha256` from the very string the peer projects
(`_githubEthosPrerequisites`, `_gitlabEthosPrerequisites`). A change to the command therefore
changes the record in the same projection, and `tools.ci.project` reports drift if either is edited
by hand. The digests it computes equal the ones ETHOS computes from the generated files
(`ci_steps` and `inline_shell` of the installed beta.14, run on this head). Writing the record by
hand would keep a second copy of the digest that only a later refusal could correct.

## Risks / Trade-offs

**R1 — `libatomic1` may be absent from GitHub's image.** Its software list does not name it; I
infer it from `gcc` 13, whose `libgcc-13-dev` depends on `libatomic1` on amd64. If it is absent,
the job is in case 3 or 4 — the behaviour of today, not worse — and its log says
`installing: libatomic1`. This cannot be measured locally; the first hosted run measures it.

**R2 — GitLab's behaviour is unchanged only if its image lacks `openssh-client`.** Then it is in
case 3, refreshing and installing one package instead of three. If the image ever gains it, the
job skips apt entirely, which is the intended outcome.

**R3 — Shell in the model.** The command is minimal operating-system glue with no native owner:
apt has no "install if missing" form that avoids a refresh on an image without package lists. Its
control flow is tested with stand-ins for `dpkg-query`, `apt-get` and `sudo`, under both peers'
shell options; the real tools run on the hosted jobs.

## Migration

The model and both projections change in one commit. Rollback is reverting that commit; there is
no runtime, data or external state.
