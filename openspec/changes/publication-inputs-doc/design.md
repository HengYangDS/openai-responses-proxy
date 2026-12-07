# Design

## Context

The publication commands read their trust from two environment variables and
their Git URLs from arguments. `tools/release/publication/__main__.py` reads
`OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` and `RELEASE_ASSET_TRUST` as strings;
`github/publish.py` and `tools/release/artifact/signing.py` write each value,
with one final newline, to a temporary `allowed-signers` file before checking a
signature. `verify` instead takes `--gitlab-anchor` and `--github-anchor` as
paths, and `tools/release/publication/git.py` refuses one that is not a regular
file. `verify` fetches each tag into a new bare repository with the environment
`tools/git_environment.py` builds for it: every `GIT_*` variable dropped,
`GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` pointed at the null device,
`GIT_CONFIG_NOSYSTEM` and `GIT_TERMINAL_PROMPT=0` set. No credential helper is
configured there, and Git never asks for one. A fetch over SSH still runs the
caller's `ssh`, which reads its own configuration and agent.

The supply reading on 2026-12-07 at 06:35:04Z covered the 46 pins that
`pyproject.toml`, `package.json`, `.config/mise/config.toml`,
`.config/ci/graph/toolchains.cue` and `.config/ci/peers/gitlab/pipeline.cue`
declare. One pin moves: the Renovate image admits 45.16.1; 45.16.2, 45.16.3,
45.17.0 and 45.17.1 are younger than the 24-hour and 30-minute age. Mise
2026.12.4 is younger than the age too, so the GitLab image stays on 2026.12.3.
The reading compares stable releases only and leaves the ETHOS pre-release pin
to the rule that owns it. A dry run of `uv lock --upgrade` under the
repository's own 24-hour `exclude-newer`, repeated at a cutoff of 24 hours and
30 minutes, moves one package: `virtualenv` 21.15.14 to 21.16.0, uploaded
2026-12-05T04:35:34Z. `npm update --package-lock-only --dry-run` at the same
cutoff reports the npm lock up to date.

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

The guide names what fetches without a credential helper: a public HTTPS URL,
or an SSH URL that the caller's `ssh` authenticates. Which of those a given
Forge offers is that host's fact and stays out of a portable document.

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

- [The guide drifts from the code again] → Each sentence names the module that
  owns the behavior, so a change there leads to the paragraph that describes it.
