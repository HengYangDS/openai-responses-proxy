# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it. `v8.0.5` is at `049efd61`; `dev` is at
`173e0d89`, 105 commits later.

Measured in the lane at `173e0d89` on 2026-12-11 13:5x CST:

| Fact                      | Value                                                                                                                      | How it was read                                      |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Payload delta since 8.0.5 | 6 files under `src/openai_responses_proxy/lifecycle/` (+190/−24) and `pyproject.toml` (+2/−2), 7 files and +192/−26 in all | `git diff --stat v8.0.5..HEAD -- src pyproject.toml` |
| Supply moves due          | filelock 4.4.1→4.4.2, renovatebot/renovate 45.25.2→45.25.3, 1 `uv.lock` entry                                              | `mise run supply` at 2026-12-11T05:57:52Z, 48 rows   |
| Held pins                 | 8, including `uv` (pin 0.13.14, admitted 0.13.13)                                                                          | same reading                                         |
| Declared age              | `1 day, 0:30:00`                                                                                                           | `docs/evidence/supply-reading.json`                  |

## Goals / Non-Goals

**Goals:**

- Record release 8.0.6 on a head that passes every release gate, with both Forges holding one signed tag and one
  verified bundle for it.

**Non-Goals:**

- No change to the supported Python line, `requires-python`, the command line or the installed payload's format; no
  installation or service lifecycle.

## Decisions

**D1 — The release carries the lifecycle repairs and the repository's own behaviour changes, and says which is
which.** A reader of the Changelog must be able to tell that the payload moved. The Changelog entries already say
what each Change did; the release does not restate them.

**D2 — The three admissible supply moves are taken, and `uv` stays recorded as held.** The standing policy asks a
release to refresh the declared supply. `uv`'s pin leads its own admitted release because the owner moved it ahead
of the release age in `python-3-14-11`; the reading keeps that fact rather than hiding it, and no later release
should read it as an unapplied move.

**D3 — The predecessor check runs against 8.0.5's published asset, before the proof.** A change that sets a new
`VERSION` must show that the previous release's asset still admits. The fixture admits the published 8.0.5 archive
against its signed checksums and the repository's trust anchor, and the reading is kept in the lane's evidence.

**D4 — The tag is a signed annotated tag on the accepted head, published to each Forge independently.** One
product assembler builds the bundle: GitHub's tag pipeline's `release-assets` job runs `tools.release.artifact
assemble … --sign` and attests it; GitLab's `verify-release-tag` job checks the tag's metadata and signature and its
own run, and builds nothing. Both Releases are then created from that one verified bundle with `both
--gitlab-credential-kind glab` and read back with `verify --json`.

## Risks / Trade-offs

**R1 — The asset is not byte-comparable with 8.0.5's.** The lifecycle repairs and the interpreter both change what
the bundle carries. Acceptance is the release gates, the tag pipelines on both Forges and `verify`'s `verified` and
`tree_equal`, not a comparison with the previous asset.

**R2 — A held pin rides into the release.** `uv` 0.13.14 is inside its release age until 2026-12-11T15:17:38Z. The
release records the pin, the admitted release and the owner's decision, so the next refresh reads a known state
rather than a surprise.

## Review

One independent review, by an agent that had not seen the Change, at `05f2ec79`. Two Important findings, both
answered above; one Minor, closed by re-running the gates; one Nit, deferred.

- **Important — the payload delta's files.** The Context table and the proposal named seven files under
  `lifecycle/`. `git diff --stat v8.0.5..173e0d89 -- src` gives six files and +190/−24; the seventh is
  `pyproject.toml`, +2/−2, the filelock 4.3.3→4.4.1 pin and a dev-only ty 1.2.0→1.3.0 that does not ship. Both
  documents now state the split, and the proposal counts the filelock pin among what the payload gained over
  8.0.5's.
- **Important — D4 attributed a bundle build to each Forge.** Only GitHub's `release-assets` job runs
  `tools.release.artifact assemble … --sign`; GitLab's `verify-release-tag` runs the metadata tag check,
  `tools.release.tag_signature` and `tools.quality.repository`. D4 now assigns the build to one Forge.
- **Minor — task 2.1 named no evidence file.** The five gates were re-run at the review head and their output kept
  in the lane (`build/ethos/proxy-864c4964/release-2-1-20261211.txt`), and the task names it.
- **Nit — the reading writes this host's path into a tracked file** (`docs/evidence/supply-reading.json`'s
  `"root"`). It is tool-authored by `tools/quality/supply.py`'s `reading()` and was already in 8.0.5's reading, so
  this Change only rewrites the line. Deferred: the fix belongs to the tool, and a release record is not the place
  to change released behaviour. It goes to a successor Change on that module.
