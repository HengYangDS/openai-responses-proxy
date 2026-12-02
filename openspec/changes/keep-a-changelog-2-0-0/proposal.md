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

- `CHANGELOG.md` names Keep a Changelog 2.0.0 and Semantic Versioning 2.0.0 by their pinned URLs. An entry under
  `Unreleased` notes the switch.
- The release metadata check requires both pinned URLs and names the missing one.
- The release policy states which interfaces a major version covers.
- The contribution guide carries the brief for writing changelog entries.

No behavior of the installed product changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the changelog requirement names Keep a Changelog 2.0.0 and Semantic Versioning 2.0.0, pinned
  in the preamble.

## Impact

- `CHANGELOG.md`, `tools/release/metadata.py`, `tests/release/test_metadata.py`.
- `docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`.
- ETHOS's repository paradigm also names Keep a Changelog 1.1.0, and its check accepts the unchanged format. Whether
  ETHOS will pin 2.0.0 and derive each repository's preamble line is open in ETHOS. If it derives the line, this
  repository adopts the derivation in a later Change.
