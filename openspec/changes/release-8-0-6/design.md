# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it. `v8.0.5` is at `049efd61`; `dev` is at
`173e0d89`, 105 commits later.

Measured in the lane at `173e0d89` on 2026-12-11 13:5x CST:

| Fact                      | Value                                                                         | How it was read                                      |
| ------------------------- | ----------------------------------------------------------------------------- | ---------------------------------------------------- |
| Payload delta since 8.0.5 | 7 files under `src/openai_responses_proxy/lifecycle/`, +192/−26               | `git diff --stat v8.0.5..HEAD -- src pyproject.toml` |
| Supply moves due          | filelock 4.4.1→4.4.2, renovatebot/renovate 45.25.2→45.25.3, 1 `uv.lock` entry | `mise run supply` at 2026-12-11T05:57:52Z, 48 rows   |
| Held pins                 | 8, including `uv` (pin 0.13.14, admitted 0.13.13)                             | same reading                                         |
| Declared age              | `1 day, 0:30:00`                                                              | `docs/evidence/supply-reading.json`                  |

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

**D4 — The tag is a signed annotated tag on the accepted head, published to each Forge independently.** Each Forge's
tag pipeline builds and attests the bundle on the release commit; the Releases are then created from one verified
bundle with `both --gitlab-credential-kind glab` and read back with `verify --json`.

## Risks / Trade-offs

**R1 — The asset is not byte-comparable with 8.0.5's.** The lifecycle repairs and the interpreter both change what
the bundle carries. Acceptance is the release gates, the tag pipelines on both Forges and `verify`'s `verified` and
`tree_equal`, not a comparison with the previous asset.

**R2 — A held pin rides into the release.** `uv` 0.13.14 is inside its release age until 2026-12-11T15:17:38Z. The
release records the pin, the admitted release and the owner's decision, so the next refresh reads a known state
rather than a surprise.
