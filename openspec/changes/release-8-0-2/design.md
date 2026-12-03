# Design: release 8.0.2

## Context

On 2026-12-03 the owner authorized publishing 8.0.2. The supply chain move
(certifi 2026.11.20, Cyclopts 5.5.3, filelock 4.3.2) and the release
publication gate landed on both Forges' `dev`, and `CHANGELOG.md` lists both
entries under Unreleased. `VERSION` is still 8.0.1. No product code changes.

## Goals / Non-Goals

Goals:

- `VERSION` is `8.0.2`.
- The two Unreleased entries become `## [8.0.2] - 2026-12-03` and Unreleased
  stays empty.

Non-Goals:

- Any other change to the 8.0.2 entries.
- Tagging, publishing, installing or upgrading the release; those follow the
  landing as lifecycle steps.

## Decisions

- D1. The release record is the only file change. `tools.release.metadata
  --prepare-release` is the acceptance for the moved entries; releasing with
  an Unreleased section is refused by that check, so the alternative of
  leaving the entries in place cannot produce a release.
- D2. The lane head passes the ETHOS full proof under a host ticket before
  landing, as for any Change; the proof runs on the release record with no
  code delta.

## Risks / Trade-offs

- A wrong date or version string in the release record would fail
  `--prepare-release` before any tag exists, so the check itself bounds this
  risk. No platform behavior rests on this Change; nothing here needs a
  measurement.
