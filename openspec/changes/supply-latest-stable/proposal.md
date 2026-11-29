## Why

On 2026-11-29 the owner asked that ETHOS and every repository it governs move their supply chain to the latest stable
releases, and confirmed the reading that every third-party pin moves to its latest stable release at the repository's
release age, each repository in its own lane. Python stays on 3.14, not 3.15. The ETHOS pin moves only when a new
ETHOS release is bound. A registry reading on 2026-11-29 at 08:07Z found ten pins behind their latest stable release
at the 24-hour age, and one image whose tag now names a rebuilt digest.

## What Changes

- Seven direct Python dependencies move to their latest stable releases: `certifi` 2026.11.20, `cyclopts` 5.5.3,
  `filelock` 4.3.2, `coverage` 7.17.5, `pyyaml` 6.0.4, `ruff` 0.17.6 and `ty` 0.0.112. uv resolves its lock again under
  its release age, so the packages that only the lock pins move as well.
- uv moves to 0.13.10 together with its required version, the two GitLab uv images and the `setup-uv` Action, which
  moves to v10.4.0.
- CUE moves to 0.18.0. Its new default formatter rewrites the layout of the CUE sources, and the Forge projections
  that they render must stay byte-identical.
- The pinned Renovate image that validates and inspects the dependency policy moves to 45.3.2.
- The release image `python:3.14.10-bookworm` keeps its tag and takes the digest the tag names now.
- The npm and Mise locks are resolved again, and `CHANGELOG.md` records the move under Unreleased.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The `ci-diagnostics` requirement "Supply-chain pins are current and reproducible" asks for current stable
releases through one declaration per ecosystem, and the `release-governance` requirement "Dependency updates follow
release age and kind" asks for the release age and a deliberate admission of toolchains, Actions, images and pre-1.0
or major versions. This Change applies both. This Change declares `skip_specs: true`.

## Impact

`pyproject.toml`, `uv.lock`, `package-lock.json`, `.config/mise/config.toml`, `.config/mise/mise.lock`,
`.config/mise/uv.toml`, the CUE sources under `.config/ci/`, the Forge projections that they render, and
`CHANGELOG.md`.

- **Local checks and hosted CI:** every gate runs the new releases. The GitHub jobs install uv through `setup-uv`
  v10.4.0 and the GitLab Python jobs run the 0.13.10 images.
- **Publication, installation and runtime:** the next release asset bundles the moved runtime dependencies (`certifi`,
  `cyclopts` and `filelock`) and is built in the rebuilt release image. Installation and the running proxy do not
  change until that release is installed.
- **Non-goals:** the ETHOS pin and Python 3.14 only, which follow ETHOS 0.2.0-beta.13 in their own Changes; Python
  3.15; the release image's Debian release; releases younger than the 24-hour age on the day the lane lands.
