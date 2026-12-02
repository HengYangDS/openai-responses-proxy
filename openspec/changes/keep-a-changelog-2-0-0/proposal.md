## Why

The repository's version policy follows the latest stable release of every convention it declares, and the owner
asked on 2026-12-02 that Keep a Changelog 2.0.0 be adopted as early as possible, before its maintainers tag it.
`CHANGELOG.md`, the release metadata check, its tests and the release-governance specification all name 1.1.0.

Keep a Changelog 2.0.0 keeps the 1.1.0 format: the six change types, the dated version headings and the `Unreleased`
section. It changes the guidance. Five parts of it bear on what this repository writes or checks:

- The preamble pins the version of each convention it names.
- Change types are listed in order of urgency.
- An empty change type is omitted.
- A breaking change carries a `**Breaking:**` marker, and the project states which interfaces its versions cover.
- A `Security` entry with a CVE identifier opens with it.

The guidance also says to leave past entries as they are, to apply the new conventions from the next release on, and
to record the brief for writing entries where contributors and coding agents read it.

## What Changes

- `CHANGELOG.md` names Keep a Changelog 2.0.0 and Semantic Versioning 2.0.0 by their pinned URLs, and its
  `Unreleased` section notes the switch.
- The release metadata check requires both pinned URLs and refuses a change type without an entry. From the first
  release after 8.0.1 on, it also requires the change types in the order Security, Removed, Changed, Deprecated,
  Fixed, Added. Sections of 8.0.1 and earlier keep the order they were published in.
- The release policy states which interfaces a major version covers, and the contribution guide carries the brief for
  writing changelog entries.

No behavior of the installed product changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the changelog requirement names Keep a Changelog 2.0.0 and Semantic Versioning 2.0.0,
  refuses empty change types, and orders change types by urgency from the first release after 8.0.1.

## Impact

- `CHANGELOG.md`, `tools/release/metadata.py`, `tests/release/test_metadata.py`.
- `docs/governance/release-and-change-policy.md`, `CONTRIBUTING.md`.
- ETHOS's repository paradigm also names Keep a Changelog 1.1.0, and checks only the heading grammar, which 2.0.0
  keeps. Whether ETHOS will pin 2.0.0 and derive each repository's preamble line is open in ETHOS. If it derives
  the line, this repository adopts the derivation in a later Change.
