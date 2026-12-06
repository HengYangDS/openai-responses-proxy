# Design: release 8.0.3

## Context

The owner adopted a plan of three steps on 2026-12-05: close the standing
supply refresh, then let the GitLab publisher use the host's `glab` login, then
publish one release; installation needs a separate word from the owner. The
first two Changes landed on both Forges' `dev` at `e50f4321` on 2026-12-06, and
the `dev` runs of both Forges passed on that commit. `CHANGELOG.md` lists their
entries under Unreleased: five under Changed and one under Removed. `VERSION`
is 8.0.2 and both Forges' `main` still names `v8.0.2`.

## Goals / Non-Goals

Goals:

- The supply is refreshed at this Change's close, as every Change's close
  requires.
- `VERSION` is `8.0.3`; the Unreleased entries become `## [8.0.3] - 2026-12-06`
  and Unreleased stays empty.
- `v8.0.3` is tagged and published to both Forges and `verify` reports it
  verified.

Non-Goals:

- Installing or upgrading 8.0.3 on this host. That needs the owner's separate
  word.
- Changing any publication command, credential kind or release check.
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
  30-minute buffer. The reading at 2026-12-06 03:21Z over 42 pins moved four
  and held `ty` 1.2.0 until 03:33:40Z, when it passed the age; the refresh then
  moved five: `cyclopts` 5.7.2 to 5.7.3 and `filelock` 4.3.2 to 4.3.3, which
  the release assets bundle; `ty` 1.1.0 to 1.2.0; uv 0.13.12 to 0.13.13 in the
  Mise pin, uv's `required-version` and the GitLab uv image, whose digest is
  read from the registry; and the local Renovate image 45.15.1 to 45.15.3.
  Renovate 45.16.0 is younger than the age. The uv and npm locks keep their
  other resolutions; `uv lock --upgrade-package` moves only the named packages.
- D3. The released section states what 8.0.3 carries. Its supply entries were
  written as each Change landed, so they name versions that a later refresh
  replaced (`cyclopts` 5.7.1 and 5.7.2, uv 0.13.12, Mise 2026.12.2, Renovate
  45.14.1 and 45.15.1). The release record keeps every entry and rewrites only
  those version sentences, so that each names the version the release carries;
  the alternative of appending this refresh as a seventh entry would leave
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
- D5. Every head that lands passes the ETHOS full proof under a host ticket
  first. The proof is a landing precondition, not a task.

## Risks / Trade-offs

- The `glab` kind runs against a real GitLab host for the first time. Its unit
  tests pin both storage shapes and the failure paths, but not a live host. If
  GitLab publication fails, GitHub's Release stands, `both` exits nonzero, and
  the GitLab side is repaired with the same bundle under this Change; the tag
  is never rewritten.
- `ty` 1.2.0 is a minor release of the type checker and may report new
  diagnostics. The quality session runs before the review and the proof, so a
  new diagnostic is answered in the lane before anything lands.
- The bundle expires seven days after the GitHub tag run. Publication follows
  the tag runs within the same session, so the window is not at risk unless a
  Forge is unavailable for days.
