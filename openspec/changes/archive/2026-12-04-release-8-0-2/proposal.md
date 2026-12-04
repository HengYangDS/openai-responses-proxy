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
say which host login each command uses. A host whose only GitLab credential is
a `glab` login cannot run the GitLab publisher, and the document did not say
so. On 2026-12-04 the owner asked that the document be corrected now, in this
Change.

## What Changes

- `VERSION` is set to `8.0.2`.
- `CHANGELOG.md` moves the two Unreleased entries to `## [8.0.2] - 2026-12-03`
  and leaves Unreleased empty.
- `docs/operations/forge-operations.md` states that dual-Forge publication is
  complete only when `verify` exits 0, and which credential each command reads:
  GitHub publication runs through the host's `gh` login, GitLab publication
  reads only its declared token, and `verify` reads GitHub through `gh` and
  GitLab through `glab`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The release record and one operations document change, and no behavior
does. This Change declares `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md` and `docs/operations/forge-operations.md` only.

- **Local proof and hosted CI:** the release metadata check reads the moved entries.
- **Publication, installation and runtime:** none in this Change. The tag
  `v8.0.2` names the release commit `29d2e1fd`, and 8.0.2 was published from
  it after the release record landed. The document correction lands after that
  tag and is not part of 8.0.2.
- **Non-goals:** any other change to the 8.0.2 entries; installing or upgrading
  the release; changing which credential a publication command reads.
