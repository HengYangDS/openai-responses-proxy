## Why

On 2026-12-05 the owner adopted a plan of three steps: close the standing supply
refresh, then let the GitLab publisher use the host's `glab` login, then publish
one release. Both Changes landed on both Forges' `dev` on 2026-12-06 and their
`dev` runs passed. `CHANGELOG.md` lists their entries under Unreleased and
`VERSION` is still 8.0.2, so the release record must move before a tag exists.
The release is also the first real use of the `glab` credential kind.

## What Changes

- The standing supply refresh runs at this Change's close and moves every pin
  whose newest stable release has passed the release age.
- `VERSION` is set to `8.0.3`.
- `CHANGELOG.md` moves the Unreleased entries to `## [8.0.3] - 2026-12-06` and
  leaves Unreleased empty. The version sentences in its supply entries name the
  versions 8.0.3 carries.
- After the release record lands, `v8.0.3` is tagged on the release commit and
  published to both Forges, and the release bundle is published to both, GitLab
  through `--gitlab-credential-kind glab`. Publication is complete when
  `verify` reports the release verified.
- The `glab` credential kind is repaired inside this Change after its first
  live use failed, and the repair is recorded under `## [Unreleased]` for the
  next release rather than shipped in the already published 8.0.3 (D6). This
  Change therefore changes a publication command path; the tag and the
  published assets do not carry it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The release record, the supply pins and the publication of one release
change, and no requirement does. This Change declares `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, the supply pins and their locks and projections:
`pyproject.toml`, `uv.lock`, `.config/mise/config.toml`, `.config/mise/mise.lock`,
`.config/mise/uv.toml`, `.config/ci/peers/gitlab/pipeline.cue` and
`.gitlab-ci.yml`.

- **Local proof and hosted CI:** the release metadata check reads the moved
  entries; the quality and behavior gates run on the moved pins.
- **Publication:** one new tag and one Release on each Forge. Published tags
  and earlier Releases are not rewritten.
- **Installation and runtime:** none. Installing or upgrading 8.0.3 on this
  host needs the owner's separate word and is not part of this Change.
