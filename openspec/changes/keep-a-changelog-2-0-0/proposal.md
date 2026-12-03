## Why

The owner asked on 2026-12-02 that Keep a Changelog 2.0.0 be adopted as early as possible, before its maintainers
release it. `CHANGELOG.md`, the release metadata check, its tests and the release-governance specification all name
1.1.0.

Keep a Changelog 2.0.0 keeps the 1.1.0 format: the six change types, the dated version headings and the `Unreleased`
section. What changes is the guidance. Three parts of the page that the pinned URL serves bear on this repository:

- The preamble pins the Keep a Changelog version it follows.
- A breaking change carries a `**Breaking:**` marker, and the project states which interfaces its versions cover.
- A `Security` entry with a CVE identifier opens with it.

The page also asks that the brief for writing entries be recorded where contributors and coding agents read it.

## What Changes

- `CHANGELOG.md`'s preamble carries one sentence naming both conventions, with links that name no version, and
  names no version of either.
- The release metadata check requires that sentence, refuses a preamble that names a convention version, and names
  what it needs.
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
- ETHOS's repository paradigm holds the version each repository follows. ETHOS 产品构建 stated the shared preamble
  sentence on 2026-12-03 13:21; the owner's direction of 2026-12-02 is that the preamble name no version. Read on
  2026-12-03: no code on ETHOS's dev reads a changelog preamble, so its gates accept the new sentence.
