## Why

The owner asked on 2026-12-02 that Keep a Changelog 2.0.0 be adopted as early as possible, before its maintainers
release it. `CHANGELOG.md`, the release metadata check, its tests and the release-governance specification all name
1.1.0.

Keep a Changelog 2.0.0 keeps the 1.1.0 format: the six change types, the dated version headings and the `Unreleased`
section. What changes is the guidance. Three parts of the page that the 2.0.0 URL serves bear on this repository:

- The preamble pins the Keep a Changelog version it follows. On the owner's later direction of 2026-12-02 this
  repository departs from that rule: the changelog names no version, and ETHOS records it once for every governed
  repository.
- A breaking change carries a `**Breaking:**` marker, and the project states which interfaces its versions cover.
- A `Security` entry with a CVE identifier opens with it.

The page also asks that the brief for writing entries be recorded where contributors and coding agents read it.

## What Changes

- `CHANGELOG.md`'s preamble carries the sentence shared by every governed repository, which names both conventions
  with links to their sites and no version.
- The release metadata check requires that sentence and refuses a preamble that carries a version number or a link
  below either site's root, quoting what it found.
- The release policy states which interfaces a major version covers.
- The contribution guide carries the brief for writing changelog entries.

No behavior of the installed product changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the changelog follows Keep a Changelog, versioned by Semantic Versioning, and its preamble
  names no version of either.

## Impact

- `CHANGELOG.md`, `tools/release/metadata.py`, `tests/release/test_metadata.py`.
- `docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`.
- ETHOS records the Keep a Changelog version for every governed repository; on 2026-12-03 its record still names
  1.1.0, and its maintainers plan the move to 2.0.0. ETHOS's maintainers set the shared sentence on 2026-12-03, after
  the owner's direction of 2026-12-02 that the changelog name no version. No code on ETHOS's `dev` reads a changelog
  preamble, so its gates accept the sentence.
