## Why

On 2026-12-03 the owner asked that 8.0.2 be published. The supply chain upgrade
(certifi 2026.11.20, Cyclopts 5.5.3, filelock 4.3.2) and the publication gate that
writes nothing to a Forge before that Forge's tag CI has passed landed on both
Forges' `dev`; `CHANGELOG.md` still lists both entries under Unreleased, so the
release record must be moved before tagging.

## What Changes

- `VERSION` is set to `8.0.2`.
- `CHANGELOG.md` moves the two Unreleased entries to `## [8.0.2] - 2026-12-03`
  and leaves Unreleased empty.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The release record changes, and no behavior does. This Change declares
`skip_specs: true`.

## Impact

`VERSION` and `CHANGELOG.md` only.

- **Local proof and hosted CI:** the release metadata check reads the moved entries.
- **Publication, installation and runtime:** none in this Change. Tagging and
  publishing 8.0.2 follow its landing, as lifecycle steps.
- **Non-goals:** any other change to the 8.0.2 entries; installing or upgrading
  the release.
