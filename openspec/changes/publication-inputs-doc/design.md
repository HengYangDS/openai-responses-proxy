# Design

## Context

The publication commands read their trust from two environment variables and
their Git URLs from arguments. `tools/release/publication/__main__.py` reads
each variable as a string; `github/publish.py` and
`tools/release/artifact/signing.py` write the value, with one final newline, to
a temporary `allowed-signers` file before checking a signature. `verify` instead
takes `--gitlab-anchor` and `--github-anchor` as paths, and
`tools/release/publication/git.py` refuses one that is not a regular file.
`verify` fetches each tag into a new bare repository with
`immutable_remote_proof_environment` from `tools/git_environment.py`: every
`GIT_*` variable dropped, `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` pointed at
the null device, `GIT_CONFIG_NOSYSTEM` and `GIT_TERMINAL_PROMPT=0` set. No
credential helper is configured there, and Git asks nothing on the terminal. A
fetch over SSH still runs the caller's `ssh`, which reads its own configuration
and agent.

8.0.4's publication on 2026-12-07 measured both: `both` refused the GitHub tag
signature while `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` held a path and
created the Release once it held the file's text, and `verify` reported
`gitlab.remote_git_evidence_invalid` for the GitLab HTTP URL and verified with
the SSH URL; the archived `release-8-0-4` task 3.2 records the verified run.

The supply reading and the two lock dry runs of this Change, with their times
and results, are in `tasks.md` under task 2.1.

## Goals / Non-Goals

**Goals:** a maintainer who follows the guide passes each trust input in the
form its command reads and gives `verify` Git URLs that fetch in isolation; the
Change's close carries the supply refresh the policy asks of every change.

**Non-Goals:** changing what the publication commands accept, making `verify`
inherit configuration, or naming this host's Forge addresses in the guide.

## Decisions

### D1. Correct the two paragraphs the reader meets

The trust sentence follows the `both` example, and the isolation sentence is in
the `verify` paragraph. Each correction goes where the reader already looks,
rather than into a new section that the examples would not point to.

### D2. Name the kinds of URL that work, not one host's addresses

The guide names what fetches without a credential helper: a public HTTP or
HTTPS URL, or an SSH URL that the caller's `ssh` authenticates through its own
configuration or agent. Which of those a given Forge offers is that host's fact
and stays out of a portable document.

### D3. Leave the isolation as it is

Letting `verify` read the caller's credential helper would make its verdict
depend on the checkout it runs from, which its isolation exists to prevent.
The guide is what was wrong.

### D4. Record the refresh that 8.0.4 missed as this Change's move

The 8.0.4 entry says that neither lock took a newer admitted release; that
refresh read the declared pins and did not dry-run the locks, and `virtualenv`
21.16.0 was already past the age then. A published entry is not rewritten, so
this Change's `### Changed` entry takes the release and says it was missed.

## Risks / Trade-offs

- [The guide drifts from the code again] → Nothing in the code points back to
  these paragraphs, so a change to the trust inputs or to the isolated
  environment can leave them stale. The trade-off is accepted for a
  two-paragraph correction; the guide links the environment's owner, and a stale
  sentence would surface as the same kind of refusal it describes.
