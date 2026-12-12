# Design

## Context

Commit admission runs the pinned ETHOS release, which expects three Debian packages beside its
bundled runtime: `git`, `libatomic1` and `openssh-client` (`#EthosRelease.linuxPackages` in
`.config/ci/graph/proof.cue`). Both peers have provided them with two commands: refresh every
package source, then install all three.

| Fact                                          | Value                                                                                                                                                                          | How it was read                                                                                     |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| The failure                                   | `apt-get update` exit 100 at 08:13:01Z: `packages.microsoft.com/ubuntu/24.04/prod` `403 Forbidden`, then "no longer signed"                                                    | job 150557896799 of run 48950989201, `gh run view --log-failed`                                     |
| GitHub image of that job                      | `ubuntu-24.04` 20261129.29.1                                                                                                                                                   | the same log's "Runner Image" group                                                                 |
| The last passing GitHub admission, same image | `git` and `openssh-client` untouched; `libatomic1` and the GCC 14 runtime family upgraded from `14.2.0-4ubuntu2~24.04.1` to `~24.04.2`; refresh 7.48 s, install 10.48 s        | job 150505380525 of run 48934790218 (head `1de8c668`), its "Unpacking … over" lines and step stamps |
| GitLab image, pipeline 23361                  | Mise's Debian 13 image on arm64: `openssh-client` 1:10.0p1-7+deb13u4 newly installed with `adduser`, `libedit2`, `libcbor0.10`, `libfido2-1`; `git` and `libatomic1` untouched | job 99203 trace, `glab api`                                                                         |
| Microsoft source from this host               | HTTP 200, read between 08:14Z and 08:36Z and again at 09:13:52Z                                                                                                                | `curl` of the same `InRelease`, 2026-12-12                                                          |

The Microsoft source is one of the third-party sources GitHub preinstalls on its image; the job
installs nothing from it. It answered 200 within 23 minutes of the failure, so the failure is a
property of a source the job does not need, and a full refresh makes every admission depend on all
of them.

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

1. All three present at the newest version, sources reachable: today a refresh and an install
   that changes nothing; after, no package-manager call.
2. All three present, a newer version of one available, sources reachable (GitHub today, from the
   last passing admission): today the install upgrades it and, with it, its siblings from the same
   source package; after, nothing is upgraded and ETHOS runs with the image's versions.
3. All three present, a source failing: today a refusal (this incident); after, no
   package-manager call, and the job proceeds.
4. Some missing, sources reachable (GitLab today): today and after, a refresh and an install;
   after, only the missing ones are named.
5. Some missing, a source failing: today and after, the refresh fails and the job stops before
   ETHOS runs.

Case 3 is the only change of verdict, and in it nothing the job uses was unavailable. Case 2 is a
change of behaviour, weighed in R4. Case 5 keeps the refusal: a missing prerequisite still cannot
be skipped.

Alternatives considered:

- Rerunning the job: forbidden for a runner-taken job.
- Tolerating a failed refresh (`|| true`): it would also hide case 5 and install from stale lists.
- Refreshing only Ubuntu's own sources: it binds the model to one image's file layout
  (`/etc/apt/sources.list.d/ubuntu.sources`, from runner-images' `configure-apt-sources.sh`); it is
  the place to add if case 5 ever occurs with a third-party source.
- Dropping the step: GitLab's image lacks `openssh-client`.
- A custom image: it adds a maintained artifact.
- A Mise task, ETHOS's first suggested repair, so that the CI step is one command: the task would
  hold the same shell program, appear in every developer's task list on macOS where dpkg and apt
  do not exist, and take the privilege prefix as an argument. ETHOS's paradigm names
  operating-system glue as the retained class for exactly this case (D4).
- `apt-get install --no-upgrade`: the review measured it on an offline Ubuntu 26.04 image, not the
  GitHub one; it exits 0 without network when all three are present and the lists are absent, and
  exits 100 when one is missing. It still needs a refresh-and-retry fallback for cases 4 and 5,
  which is again a shell sequence, and its behaviour with stale lists on the GitHub image is
  unmeasured; dpkg-query reads only the local database.

`tool-survey` found no installed Skill or CLI that provides operating-system packages conditionally.

**D2 — One command in the shared model, with the privilege prefix as its only parameter.**
`#EthosRelease.#linuxProvide` takes `privilege` and yields the command; GitHub instantiates it with
`sudo ` because its runner user is not root, GitLab with an empty prefix because its image runs as
root. The two projections are then textually the same command apart from that prefix, which the
test checks.

**D3 — The command's form.** It runs under GitHub's `bash -e` and GitLab's `set -eo pipefail`, so
it avoids every construct whose failure those options ignore. For each package it runs
`dpkg-query -W -f '${db:Status-Status}' "$package:$(dpkg --print-architecture)"` inside a command
substitution, and only an exact `installed` counts as present. The outcomes of that query:

1. `installed`, exit 0: present.
2. Another status word with exit 0 — `not-installed`, `config-files`, `half-installed`, `unpacked`,
   `half-configured`, `triggers-awaited`, `triggers-pending`: missing.
3. A package dpkg does not know: exit 1 and nothing on standard output, missing.
4. dpkg-query absent or failing fatally (exit 2): nothing on standard output, missing; apt then
   runs, and an image without apt fails the job.

No outcome makes a missing package pass. The query names the native architecture because an
unqualified one prints one status word per installed architecture: the review measured
`installedinstalled` for `libatomic1` with a second architecture in an offline Ubuntu 26.04
container, which would count as missing and reach the sources again, and a foreign copy could
answer for an absent native one. In an offline cached Ubuntu image (dpkg 1.23.7, arm64), the
qualified query answered `installed` for all three packages and exit 1 for an unknown one.
dpkg-query(1) documents the `db:Status-Status` field since dpkg 1.17.11 and the exit status
(Debian bookworm manual, read 2026-12-12).

Missing names collect in the positional parameters (`set -- "$@" "$package"`), which keeps them
quoted, and a final `set --` clears them, because GitLab runs the job's later lines in the same
shell. The refresh and the install are separate commands, not an `&&` list, because `-e` does not
stop at a failed command inside such a list. The command prints `present: …` or `installing: …`,
so each run records which case it met.

**D4 — The retention record is a projection of the model.** ETHOS's repository paradigm refuses
a CI step that holds a shell program (`repository_paradigm_inline_shell`) unless
`.config/ci/retained-steps.toml` names it by Forge file, job and the SHA-256 of its parsed text,
with a class (`operating-system-glue` here), owner, reason, platforms and evidence. The record is
generated by `tools.ci.project` from `#RetainedSteps` in `.config/ci/peers/retention.cue`, which
computes each digest with CUE's `crypto/sha256` from the very string the peer projects
(`_githubEthosPrerequisites`, `_gitlabEthosPrerequisites`) and takes the reason's package list from
`#EthosRelease.linuxPackages`. A change to the command therefore changes the record in the same
projection, and `tools.ci.project` reports drift if either is edited by hand. The digests it
computes equal the ones ETHOS computes from the generated files (`ci_steps` and `inline_shell` of
the installed beta.14). Writing the record by hand would keep a second copy of the digest that only
a later refusal could correct.

## Risks / Trade-offs

**R1 — GitHub is expected in case 2 and prints `present: git libatomic1 openssh-client`.** The
last passing admission found all three installed (it unpacked `libatomic1` over an installed copy).
The first hosted run on GitHub confirms it.

**R2 — GitLab is expected in case 4 and prints `installing: openssh-client`.** Job 99203 installed
only that package. If the image ever gains it, the job skips apt entirely, which is the intended
outcome.

**R3 — The qualified query is measured on dpkg 1.23.7 only.** Both CI images carry the older 1.22
series (Ubuntu 24.04 and Debian 13). If such a dpkg-query refused the qualified name, every package
would count as missing and the job would refresh and install as it does today: the outcome fails
closed. The first hosted run on each Forge measures it; this host has no cached image of either.

**R4 — ETHOS's packages now keep the image's versions.** Today's install upgraded `libatomic1` and
the GCC 14 runtime family on every GitHub admission, as a side effect of naming an installed
package, at 17.96 s for the two steps. ETHOS declares the packages, not their versions, and the
image version is in every job log, so the versions it runs with are now those of a recorded image
rather than of whatever the mirror served that day. A fix to one of these packages reaches the job
when GitHub rebuilds its image.

**R5 — Shell in the model.** The command is minimal operating-system glue with no native owner: on
an image without package lists apt cannot install a missing package without first refreshing every
source. Its control flow is tested with stand-ins for `dpkg`, `dpkg-query`, `apt-get` and `sudo`,
under both peers' shell options; the real tools run on the hosted jobs. The hosted runs of the
landing are read under `docs/operations/forge-operations.md`'s last landing step against R1 and R2.

## Migration

The model and both projections change together. Rollback is reverting the Change's commits; there
is no runtime, data or external state.

## Review

One independent review by a fresh session that had not seen the change, 2026-12-12, of
`1de8c668..86a0545b`.

**Important 1 — the case analysis missed "all present, some out of date", which is GitHub's state.**
Correct, and verified against job 150505380525. D1 now lists it as case 2, R4 weighs it, and the
proposal no longer says the behaviour is unchanged.

**Minor 2 — two claims rested on inference while hosted measurements existed.** Fixed: the Context
table, R1 and R2 cite jobs 150505380525 and 99203.

**Minor 3 — "prints one word" is false for a package installed for two architectures, and the
outcomes were incomplete.** Fixed: the query names the native architecture, and D3 lists every
outcome. The architecture-qualified form is measured on dpkg 1.23.7 only (R3).

**Minor 4 — the stand-ins modelled only `installed` or exit 1.** Fixed: they now answer
`not-installed`, `config-files` and `half-installed` with exit 0, refuse a name without the native
architecture, fail an install, and the test checks that no positional parameter is left. Three
mutations of the command (an unqualified query, an exit-status-only query, no final `set --`) each
fail the test.

**Minor 5 — the retention reason repeated the package list.** Fixed: it joins
`#EthosRelease.linuxPackages`.

**Minor 6 — two alternatives were missing, and the reason overstated apt's limits.** Fixed: D1
records the Mise task and `apt-get install --no-upgrade` with why each was not taken, and the
reason and R5 use the narrower wording.

**Minor 7 — no task covers hosted acceptance.** Not added as a task: `openspec/config.yaml` keeps a
Change's own landing effects out of its tasks, and the hosted runs that would satisfy such a task
run only after the archive. R1, R2 and R5 state the lines the landing reads them against.

**Minor 8 — the intermediate commits `fb01fe68` and `e1742230` are not ready on their own.** Kept:
the proof and ETHOS's commit admission judge the head, earlier Changes keep intermediate commits
that did not pass every gate, and the history keeps the trail this review read.

**Minor 9 — `CONTRIBUTING.md` did not list the new projection.** Fixed.

**Nits 10 to 13.** The proposal names all three packages as present on GitHub; the code and D3 use
the same single-quoted format; the Microsoft reading carries its time; the positional parameters
are cleared after the step.
