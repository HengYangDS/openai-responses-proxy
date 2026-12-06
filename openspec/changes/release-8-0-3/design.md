# Design: release 8.0.3

## Context

The owner adopted a plan of three steps on 2026-12-05: close the standing
supply refresh, then let the GitLab publisher use the host's `glab` login, then
publish one release; installation needs a separate word from the owner. The
first two Changes landed on both Forges' `dev` at `e50f4321` on 2026-12-06, and
the `dev` runs of both Forges passed on that commit. `CHANGELOG.md` lists the
entries of all four Changes that closed since 8.0.2 under Unreleased: six under
Changed and one under Removed. `VERSION` is 8.0.2 and both Forges' `main` still
names `v8.0.2`.

## Goals / Non-Goals

Goals:

- The supply is refreshed before this Change is archived, with the archived
  head carrying the moves, as every Change's close requires.
- `VERSION` is `8.0.3`; the Unreleased entries become `## [8.0.3] - 2026-12-06`
  and Unreleased stays empty.
- `v8.0.3` is tagged and published to both Forges and `verify` reports it
  verified.

Non-Goals:

- Installing or upgrading 8.0.3 on this host. That needs the owner's separate
  word.
- Changing a publication command or release check except the one repair D6
  records: the `glab` credential kind failed on its first live use, and this
  Change fixes that path under the owner's delegation of the release.
- Moving the ETHOS pin: ETHOS has no stable release, and beta.13 stays.

## Decisions

- D1. The release is a patch, 8.0.3. The policy reserves a major version for a
  breaking change to client addressing, the command line and its JSON output,
  the installed payload's format or the supported platforms, and no Unreleased
  entry is one: the `glab` credential kind is an option of the maintainers'
  publication tool, not of the installed command, and removing Python 3.12 and
  3.13 narrows the source package's range while the release assets bundle
  Python 3.14.10 as before. No entry adds to the installed command either, so
  the release is not a minor one. 8.0.2 shipped an addition to the publication
  tool, its CI gate, as a patch in the same way. The maintaining agent chose
  the version under the owner's delegation of the release; the owner can
  change it until the tag exists.
- D2. The refresh follows the standing rule: each pin moves to its newest
  stable release that has passed the 24-hour release age plus Renovate's
  30-minute buffer, and a digest-pinned image moves to the digest its tag
  resolves to when the registry has rebuilt it. The first reading, 2026-12-06
  03:21Z over 42 pins, and a re-read after it found six moves. `cyclopts` 5.7.2
  to 5.7.3 and `filelock` 4.3.2 to 4.3.3, which the release assets bundle;
  `ty` 1.1.0 to 1.2.0, held at 03:21Z and admitted at 03:33:40Z when it passed
  the age; uv 0.13.12 to 0.13.13 in the Mise pin, uv's `required-version` and
  the GitLab uv image, whose digest is read from the registry; the local
  Renovate image 45.15.1 to 45.15.3; the release Python image, whose
  `3.14.10-bookworm` tag the registry rebuilt on 2026-12-05 02:10Z, so the
  pinned digest `fbaf9120…` moved to `13a57226…`, as 8.0.2's entry counted the
  same-kind rebuild before it; and the uv lock's `python-discovery` 1.9.9 to
  1.9.10, which the entry that states the locks take the newest releases
  their ranges admit at the release age requires. Renovate 45.16.0 is younger
  than the age. A reading that compares only versions had missed the image
  rebuild; the reading now compares every digest-pinned tag with the digest
  the tag resolves to, so the release record rests on that reading.
- D3. The released section states what 8.0.3 carries. Its supply entries were
  written as each Change landed, so they name versions that a later refresh
  replaced (`cyclopts` 5.7.1 and 5.7.2, uv 0.13.12, Mise 2026.12.2, Renovate
  45.14.1 and 45.15.1). The release record keeps every entry and rewrites only
  those version sentences, so that each names the version the release carries;
  the alternative of appending this refresh as an eighth entry would leave
  three versions of `cyclopts` in one released section.
- D4. Publication follows `docs/operations/forge-operations.md`, Tags and
  releases: `tools.release.metadata --prepare-release` on the release commit,
  then `ethos land --release`, then `ethos publish` of the tag to each Forge.
  The GitLab tag pipeline runs on this host's guests, so its push waits for a
  host ticket like any GitLab pipeline of this repository. After both tag runs
  pass, `bundle` takes the signed bundle from the GitHub tag run, `both`
  publishes it with `--gitlab-credential-kind glab`, and `verify` closes the
  publication. This Change is delivery-inclusive: it stays active until
  `verify` passes, and a closing commit then ticks 2.1 and 2.2 and archives it.
  Its reading is this one, before the release commit: the policy puts the
  refresh before the archive and the archived head carries the moves, and the
  tag, once created, fixes the release commit, so a pin that passed the age
  after the reading waits for the next Change's refresh, as the rule states
  for any release still inside the age. The predecessor journey that
  `release_compatibility` proves is 8.0.2 to 8.0.3, an unchanged payload shape,
  so the fixture's admission runs locally against the published 8.0.2 asset
  before the proof, and the handoff upgrade and rollback run in the hosted
  `Published release compatibility` jobs on the tag. `tools.release.metadata
--prepare-release` runs on the release commit itself, immediately before
  `ethos land --release`, after every commit of this lane.
- D5. Every head that lands passes the ETHOS full proof under a host ticket
  first. The proof is a landing precondition, not a task.
- D6. The `glab` kind failed on its first live host, and this Change repairs
  it. `glab 1.135.0` prints its whole `auth status` report, the
  `✓ Token found in operating system keyring: …` line included, on standard
  error, and writes nothing to standard output; the adapter parsed standard
  output alone, so `both` reported `no glab login for 192.168.64.101:18086` on
  a host whose login was present and working. Read on 2026-12-06 with the exact
  invocation the adapter makes: standard output held 0 bytes and standard
  error held the whole report (its length moves with the token and the paths,
  so no byte count is stated here as a property), and a `GET /user` with the
  value the transcript yields answered 200 as `hengyang`. The repair joins
  both streams into one transcript, as the source of the login and not as a
  token, and never glues a trailing half-line of one stream to a leading
  half-line of the other.
  Reading the transcript then exposed a second defect the first repair would
  have kept: with `GITLAB_TOKEN` set, glab prints both
  `! Token is from environment variable GITLAB_TOKEN. …` and
  `✓ Token found in environment variable GITLAB_TOKEN: <value>`, and the
  second line matched the stored-login prefix, so an environment token was
  accepted as a stored login. That contradicts the documented promise that no
  kind falls through to another source. The parser now recognises both forms,
  takes glab's `!` marker as well as `✓`, and refuses the named variable; a
  test feeds the two-line transcript glab 1.135.0 really prints.
  The tag is not rewritten: `v8.0.3` was already published to both Forges as
  `3c1ece8c…` on `ebe03ddd`, and the published assets carry no publication
  tooling, since the sdist includes only `src/openai_responses_proxy`. The
  repair therefore rides under this Change, as the first risk below names
  for a GitLab-side failure, and the Changelog records it under
  Unreleased for the next release. Both Forges hold the same signed bundle
  either way; the tag names the same commit.

## Risks / Trade-offs

- The `glab` kind ran against a real GitLab host for the first time and failed
  there (D6). Its unit tests pin both storage shapes, both streams and the
  failure paths; the first live use caught what they could not, and the repair
  was proved by them and by that host. A glab release that changes the
  report's shape again fails closed, naming `glab auth login`.
- `ty` 1.2.0 is a minor release of the type checker and may report new
  diagnostics. The quality session runs before the review and the proof, so a
  new diagnostic is answered in the lane before anything lands.
- The bundle expires seven days after the GitHub tag run. Publication follows
  the tag runs within the same session, so the window is not at risk unless a
  Forge is unavailable for days.
