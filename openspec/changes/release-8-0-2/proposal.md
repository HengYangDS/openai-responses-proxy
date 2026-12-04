## Why

On 2026-12-03 the owner asked that 8.0.2 be published. The supply chain upgrade
(certifi 2026.11.20, Cyclopts 5.5.3, filelock 4.3.2) and the publication gate that
writes nothing to a Forge before that Forge's tag CI has passed landed on both
Forges' `dev`; `CHANGELOG.md` still lists both entries under Unreleased, so the
release record must be moved before tagging.

After tagging, the first 8.0.2 Releases were made without the documented
publication commands, and `verify` refused them until both were republished.
Republishing exposed two gaps in `docs/operations/forge-operations.md`: it does
not say that publication is complete only when `verify` passes, and it does not
say which host login each command uses, so a host with only a `glab` login
looked unable to publish to GitLab. On 2026-12-04 the owner asked that the
document be corrected now, in this Change.

## What Changes

- `VERSION` is set to `8.0.2`.
- `CHANGELOG.md` moves the two Unreleased entries to `## [8.0.2] - 2026-12-03`
  and leaves Unreleased empty.
- `docs/operations/forge-operations.md` states that publication is complete only
  when `verify` reports `VERIFIED`, and that GitLab publication reads only its
  declared token while `verify` reads GitLab through the host's `glab` login.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The release record and one operations document change, and no behavior
does. This Change declares `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md` and `docs/operations/forge-operations.md` only.

- **Local proof and hosted CI:** the release metadata check reads the moved entries.
- **Publication, installation and runtime:** none in this Change. Tagging and
  publishing 8.0.2 follow its landing, as lifecycle steps.
- **Non-goals:** any other change to the 8.0.2 entries; installing or upgrading
  the release; changing which credential a publication command reads.
