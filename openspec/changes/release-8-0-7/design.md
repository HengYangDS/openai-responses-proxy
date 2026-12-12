# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it. `v8.0.6` is at `cd736e2e`; `dev` is at
`85320439`, 7 commits later, and this Change's commits bring its review head `ae504be1` to 10 commits.

Measured in the lane (readings UTC; the local day was 2026-12-12 CST throughout):

| Fact                | Value                                                                                                                                                                                                                                                                                   | How it was read                                              |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| Delta since 8.0.6   | at `85320439`: 7 commits, 21 files, +794/−69, `src/` and `pyproject.toml` unchanged; at `ae504be1` (the review head): 10 commits, 32 files, +1536/−648                                                                                                                                  | `git diff --stat v8.0.6..<head>` and `-- src pyproject.toml` |
| Supply reads        | 23:34:06Z named five moves (`cyclopts` 5.7.3→5.7.4, ruff 0.17.6→0.17.7, ty 1.3.0→1.4.0, Renovate 45.25.3→45.28.4, 3 `uv.lock` entries); 23:48:31Z named `filelock` 4.4.2→4.5.0; 23:49:40Z named none. The applied image pin is 45.28.5, which crossed the age 46 s after the first read | `mise run supply`                                            |
| Recorded reading    | 48 rows, 0 moves due, 6 held; read at 2026-12-11T23:49:40Z, written to the file at 23:50:28Z                                                                                                                                                                                            | `docs/evidence/supply-reading.json`                          |
| Held inside the age | `cyclopts` 5.7.5, `filelock` 4.5.1, OpenSpec 2.4.0, Renovate 45.30.2 and mise 2026.12.6 are newer than the admitted release; ETHOS's pin moves by its own rule                                                                                                                          | the recorded reading                                         |
| Declared age        | `1 day, 0:30:00`                                                                                                                                                                                                                                                                        | `.config/mise/config.toml` `minimum_release_age`             |

## Goals / Non-Goals

**Goals:**

- Record 8.0.7 on a head that passes every release gate, with both Forges holding one signed tag and one verified
  bundle for it.

**Non-Goals:**

- No proxy behaviour change, and no change to the supported Python line, `requires-python`, the command line or the
  installed payload's format; no installation or service lifecycle.

## Decisions

**D1 — The release records the release-tooling fix; the payload moves by the supply refresh.** The Change
`publication-input-contracts` is not part of the installed asset, so the people who install or run the proxy gain
only the two runtime dependency releases, `cyclopts` 5.7.4 and `filelock` 4.5.0; the people who release the proxy gain
the input validation and the named refusals. `filelock` is a shipped dependency: the CLI imports it at
`src/openai_responses_proxy/cli/application.py:19-20`, and PyInstaller freezes it into the native asset.

**D2 — All six admissible moves are taken across three reads, three of them admitted deliberately by this
Change's evidence, and the newer releases inside the age stay recorded as held.** The policy asks a release to move
each pin to its newest stable release past the age plus Renovate's 30-minute buffer. The read at 2026-12-11T23:34:06Z
named five moves: `cyclopts` 5.7.3→5.7.4, ruff 0.17.6→0.17.7, ty 1.3.0→1.4.0, Renovate 45.25.3→45.28.4, and three
`uv.lock` entries. Renovate 45.28.5 crossed the age at 23:34:52Z, 46 seconds after that read, so the applied pin is
45.28.5; the read at 23:48:31Z named only `filelock` 4.4.2→4.5.0, and the read at 23:49:40Z named no move. Three of
the six need admission by kind: ruff 0.17.7 is pre-1.0, the Renovate image 45.28.5 is an image, and the lock-only
distlib 0.4.5 is pre-1.0. This Change admits them on its own evidence — the refreshed pins and lock pass
`mise run quick` (646 passed), `nox -s governance`, and both dependency tasks offline against the pinned image, and
none of the three changes an interface this repository calls. The ty move to 1.4.0 is a minor release of a stable
tool, but its newer `unsound-return` check refused the old inference at `tools/quality/supply_sources.py:113`; the
repair at `c5ad841` types the empty dict. The recorded reading then keeps `cyclopts` 5.7.5, `filelock` 4.5.1, OpenSpec
2.4.0, Renovate 45.30.2 and mise 2026.12.6 as the next candidates.

**D3 — The predecessor check runs against 8.0.6's published asset, before the proof.** A change that sets a new
`VERSION` must show that the previous release's asset still admits.

**D4 — One signed annotated tag on the accepted head, published to each Forge independently; one assembler builds the
bundle.** GitHub's tag pipeline's `release-assets` job runs `tools.release.artifact assemble … --sign` and attests
it; GitLab's `verify-release-tag` job checks the tag's metadata and signature and builds nothing. Both Releases are
then created from that one verified bundle with `both --gitlab-credential-kind glab` and read back with
`verify --json`.

## Risks / Trade-offs

**R1 — The release carries almost no user-visible change.** Its value is that the next release runs the corrected
publisher, and the release record and tag make that auditable.

**R2 — Two newest releases wait.** `cyclopts` 5.7.5 and Renovate 45.30.2 are inside the release age; the reading
records them so the next refresh moves them.

## Review

One independent review read the Change at `ae504be1` — a fresh agent session that had not seen it — and returned
four Important findings, five Minor and three Nit. Each answer below names the document it changed.

### Important

1. **`CHANGELOG.md` recorded a fix that never shipped.** The second `Fixed` entry repeated the 8.0.6 note about
   `gitlab --credential` and `--trust`; `v8.0.6` never accepted either option (`git grep` at that tag finds only
   `--credential-kind`), and the flags existed only in intermediate commits of the archived Change. `tasks.md` 1.2
   built on the same error. Answered: the entry is removed, the section holds one `Fixed` entry and one `Changed`
   entry, and 1.2 says one `Fixed` entry.
2. **The payload omitted `filelock`.** proposal.md and D1 counted only `cyclopts`, though `filelock` is a runtime
   dependency (`pyproject.toml:15`) imported by the CLI (`src/openai_responses_proxy/cli/application.py:19-20`) and
   frozen into the asset. Answered: D1 and proposal.md Impact name `cyclopts` 5.7.4 and `filelock` 4.5.0 as the two
   payload moves.
3. **Three counts for one fact.** proposal.md said six moves, design.md five, `tasks.md` eight, and the recorded
   reading says `moves: 0`. Answered: the readings and the applied moves are told apart once. Reads named five
   (23:34:06Z), then one (23:48:31Z), then none (23:49:40Z); the applied moves are six; the recorded reading reports
   no move due because it was taken after the refresh.
4. **Deliberate admission was not recorded.** The policy and `release-governance` admit pre-1.0, image and lock-only
   pre-1.0 moves by the Change's own evidence. Answered: D2 records the admission of ruff 0.17.7, the Renovate image
   45.28.5 and distlib 0.4.5, with the gates that carry it.

### Minor

5. **`tasks.md` 1.4 cited an evidence file that the lane does not hold, and described a pytest helper as a command
   that exits.** Answered: 1.4 states that `admitted_predecessor`
   (`tests/release/compatibility/fixtures.py:81`) ran under pytest and that its reading is kept in the root
   repository's `build/ethos/proxy-358ac825/predecessor-admission.txt`, and it no longer claims the fixture printed
   a line.
6. **`tasks.md` 2.1 claimed five gates without an artifact for four of them.** Answered: every gate now keeps its
   output under `build/ethos/proxy-358ac825/`, and 2.1 names each file with its reading.
7. **The `Changed` entry gave versions without their effect.** Answered: it says the installed proxy's runtime
   moves and its interface does not.
8. **proposal.md said every commit was the publication-input Change.** Answered: five carry it and two record the
   8.0.6 archive (`88a7d5b7`, `c04560a4`), as the commit list shows.
9. **The Context table was stale at the review head, and the ty repair was unrecorded.** Answered: the table gives
   both heads with their counts, says the readings are UTC on a 2026-12-12 local day, and D2 records the ty 1.4.0
   repair at `c5ad841`.

### Nit

10. **The Renovate move was attributed to the first read, which named 45.28.4.** Answered: the reads and the
    applied pin are stated separately; 45.28.5 crossed the age 46 seconds after the 23:34:06Z read.
11. **The reading still writes the lane's absolute `root`.** Deferred, as 8.0.6's review deferred it: the field is
    written by the supply tool, holds no secret, and no reader of the reading needs to act on it. It is recorded
    here as open so the next Change that touches the tool closes it.
12. **Two gates carried the same exact-midnight stamp with no artifact.** Answered: 1.1 keeps the first
    `--prepare-release` reading that followed 00:00Z, and 2.1's readings are taken again at the answered head with
    their own times and files.
