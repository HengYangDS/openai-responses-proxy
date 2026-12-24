# Proposal

## Why

`npm audit` reports three high-severity entries in this repository's development
tool lock: `tar` 7.5.24 carries 22 advisories (affected ranges `<8.0.0` and
`<8.0.2`), and it is reached through `@fission-ai/openspec` 2.4.2, whose exact
dependency `skills` 1.10.1 asks for `tar ^7.5.22`. No 7.x release carries a
fix, and 2.4.2, the latest stable OpenSpec, still pins `skills` 1.10.1.
`skills` 1.11.0 and later declare `tar ^8.1.5`.

## What Changes

- `package.json` gains an `overrides` entry that pins the transitive `skills`
  to 1.12.2, its latest stable release.
- `package-lock.json` resolves `skills` 1.12.2 and `tar` 8.1.12, and
  `npm audit --json` reports no vulnerability.
- `CHANGELOG.md` records the change under `## [Unreleased]`.

No breaking change: the product payload, wire protocol, CLI and storage are
unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change edits the repository's development tool lock and not the
product's behaviour, so `.openspec.yaml` sets `skip_specs`.

## Impact

- The development dependency tree in `package.json` and `package-lock.json`
  only: `@fission-ai/openspec`, `prettier` and their transitive packages. The
  proxy payload is the Python package and is not affected.
- Governance and CI run `openspec validate --all --strict` from this lock; that
  command and `openspec list` were exercised under the overridden tree before
  this Change was written (local proof only).
- Out of scope: changing the release age, changing the pinned OpenSpec version,
  and asking OpenSpec upstream to release a version whose `skills` dependency
  is 1.11.0 or later. None is part of this Change.
