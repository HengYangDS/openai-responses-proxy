# Design

## Context

The repository declares each pin in its own file: Python packages in `pyproject.toml`, Node tools in `package.json`,
toolchains and the Renovate image in `.config/mise/config.toml`, hosted Actions and CI images in
`.config/ci/graph/toolchains.cue`. The release age is declared once, in Mise's `minimum_release_age`, and the
proposal policy holds the value that `mise run fix` writes there.

`release-governance` requires every Change to read those declarations, fetch each input's newest stable release, move
each pin that has passed the age plus Renovate's 30-minute buffer, and refresh uv's and npm's locks at that age. Until
now that was a paragraph in `docs/governance/release-and-change-policy.md` and a reader under the ignored `build/`
directory, written for the 2026-12-09 close reading. On 2026-12-10 three Changes archived without running it, and
every gate stayed green.

## Goals / Non-Goals

**Goals:**

- One tracked command answers "what is due" from the declarations and the declared age, with no hand-kept list.
- A recorded reading makes the omission visible: a repository check fails when the reading is missing, disagrees with
  a declaration, records a move it did not apply, or predates an active Change.
- The four overdue moves land, and the reading that follows records zero due moves.

**Non-Goals:**

- A hosted, network-reading gate. The requirement asks each Change to read and move; a gate that fetched the indexes
  would fail every open pull request the moment a release crossed the age.
- A reading file inside a Change's directory. ETHOS classifies it as an uncovered material path
  (`openspec_material_path_uncovered:openspec/changes/supply-refresh-dec10/supply.json`, read in this lane), and a
  declared pin has one owner, not one per Change.
- Changing the proposal policy, the age, or any pin's own file beyond the moves this reading finds.

## Decisions

**D1: One reading file for the repository, at `docs/evidence/supply-reading.json`.**

`.config/checks/supply/reading.json` was the first choice and ETHOS refuses it: the lane's prewrite reports
`repository_paradigm_configuration_carrier:.config/checks/supply/reading.json` and asks for only native supply
configuration or `policy.toml` in that directory (read in this lane on 2026-12-10). The reading records a read at
a time rather than configuring anything, so it sits with the repository's other evidence records, is named in
`docs/evidence/evidence-policy.md`, is tracked, is rewritten only by `mise run supply:write`, and carries the time
it was read, the age it applied, and one row per declared pin.

**D2: The gate is offline and reads the recorded reading.**

`tests/quality/test_supply.py` fails when:

- a pin that a declaration owns is absent from the reading, or its declared version differs from the reading's;
- a row records an unapplied move (`move: true`) or an error;
- the reading's `age` is not the declared age with Renovate's buffer;
- the reading's `read_at` is earlier than the newest active Change's `created` date, so a Change opened today cannot
  close on yesterday's read.

The first three are exact and offline; the fourth is the one that catches today's failure, and its cost is one
network read per day in which a Change is open. What the gate cannot see is a release that crosses the age after the
reading; the next read answers that, and `mise run supply` is the command that answers it.

**D3: The age comes from Mise's declaration, and the buffer is named as Renovate's.**

The untracked reader hardcoded 24 hours and 30 minutes. The repository declares the age in `[settings]
minimum_release_age` and the policy's root age is filled from it, so the reader reads that line and adds the 30-minute
buffer that Renovate applies to a proposal, naming it as Renovate's default rather than as a repository value.

**D4: The reader derives every row from a declared source and keeps no list of pins.**

`pyproject.toml`, `package.json`, `.config/mise/config.toml` and `toolchains.cue` are read as the repository owns
them; image digests are resolved from the registry by tag on every run, because a same-tag rebuild changes the digest
without a version bump. A pin whose ecosystem the reader cannot resolve is a row with an error, not a silent skip.

`tools/quality/supply.py` owns the declarations, the age, the rows and the offline check;
`tools/quality/supply_sources.py` owns the reads from PyPI, npm, GitHub, the vendor indexes and the image
registries, so the module the gate imports holds no network code. The workstation survey of 2026-12-10 listed no
installed Skill or CLI that reads publication times across those sources. Renovate, which the repository already
runs, runs here only as `--dry-run=extract` with no network, which reads no release time.

**D5: The overdue moves land here, and one Change carries them.**

The requirement binds the read to the Change that archives, and a reading written without its moves would record
moves it did not apply — the state D2's check rejects. The first read found four: filelock 4.4.1, Python 3.14.11,
Renovate 45.24.4, and the same Renovate line at the release image. The read before the archive found Renovate
45.24.5 already past the age, so that pin moved a second time inside the same Change; a dependency that releases
daily keeps a reading moving, and what the Change owes is that its last reading carries no due move. Python is the
widest of them: `[tools]`, `mise.lock`, the release image digest in `toolchains.cue` and the Changelog's supply
sentence all name the version, and `assert_release_runtime` compares the session's interpreter with the
declaration.

## Risks / Trade-offs

- **The gate proves a record, not a fresh read.** A release that crosses the age after `read_at` is invisible to it.
  Accepted: the alternative is a network gate that breaks unrelated pull requests, and the next Change's read catches
  the release.
- **One more reading to keep honest.** A reader that silently stopped resolving a source would make its rows errors,
  which the check rejects, so the failure is loud rather than quiet.
- **The Python patch move is wide.** A partial move fails `assert_release_runtime`; the tasks move `[tools]`,
  `mise.lock`, the image digest and the Changelog together, and the proof exercises the release path.
- **The Renovate image move changes the tool that validates the policy.** Its digest is read from the registry before
  the pin is written, and `dependencies:check` and `:inspect` run the new image before the Change closes.
- **The GitLab macOS job's Mise can lag the image.** The reader keeps the earlier probe of the guest that runs that
  job and holds the image row while the guest's Mise is older; a machine without Parallels records the reason as a
  row error, which the check then surfaces rather than hiding.

## Readings

| Read                 | Command                 | Due | What it found                                                                                                                                                                                       |
| -------------------- | ----------------------- | --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-12-10T07:09:06Z | the ignored reader      | 4   | filelock 4.3.3 → 4.4.1 (line 2026-12-10T04:42:02Z), Python 3.14.10 → 3.14.11 at `[tools]` and the release image (line 2026-12-09T16:11:14Z), Renovate 45.20.7 → 45.24.2 (line 2026-12-09T06:16:55Z) |
| 2026-12-10T09:49:12Z | `mise run supply:write` | 1   | Renovate 45.24.4 → 45.24.5 (line 2026-12-09T08:55:18Z)                                                                                                                                              |
| 2026-12-10T09:51:29Z | `mise run supply:write` | 0   | 48 rows, 4 held, age 1 day 0:30:00                                                                                                                                                                  |

The last reading is the one this Change closes on. It holds filelock 4.4.1 while 4.4.2 is younger than the age
(published 2026-12-10T00:55:43Z); Renovate 45.24.5 while 45.25.3 is younger (2026-12-09T21:57:02Z); the GitLab
Mise image 2026.12.5 while the image's newest 2026.12.6 is younger (2026-12-09T11:49:48Z); and ETHOS
0.2.0-beta.14, whose releases are all pre-releases, so the row reads no stable release rather than a move.

## Migration Plan

No migration. The reading is written by this Change at its own close; nothing deployed, published or installed
changes, and a repository without a reading fails the new check with its fix command named.

## Open Questions

None.
