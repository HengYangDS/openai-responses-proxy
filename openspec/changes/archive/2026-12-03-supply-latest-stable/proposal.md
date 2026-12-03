## Why

On 2026-11-29 the owner asked that ETHOS and every repository it governs move their supply chain to the latest stable
releases, and confirmed the reading that every third-party pin moves to its latest stable release at the repository's
release age, each repository in its own lane. Python does not move to 3.15: the supported range stays 3.12 to 3.14,
and the release runtime stays 3.14.10. The ETHOS pin moves only when a new ETHOS release is bound. A registry reading
on 2026-11-29 at 08:07Z found eleven pins behind their latest stable release at the 24-hour age, and one image whose
tag now names a rebuilt digest.

## What Changes

- Seven direct Python dependencies move to their latest stable releases: `certifi` 2026.11.20, `cyclopts` 5.5.3,
  `filelock` 4.3.2, `coverage` 7.17.5, `pyyaml` 6.0.4, `ruff` 0.17.6 and `ty` 0.0.112. uv resolves its lock again under
  its release age, so the packages that only the lock pins move as well.
- uv moves to 0.13.10 together with its required version, the two GitLab uv images and the `setup-uv` Action, which
  moves to v10.4.0.
- CUE moves to 0.18.0. Its stricter closedness refuses the CI job templates as definitions, so they become hidden
  fields; its new default formatter changes the layout of the CUE sources. The Forge projections change only in the
  moved pins, and two tests follow the new names and layout.
- **Major:** the pinned Renovate image that validates and inspects the dependency policy locally moves from 44.242.0
  to 45.3.2.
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
`.config/mise/uv.toml`, the CUE sources under `.config/ci/`, the Forge projections that they render,
`tests/ci/test_projection.py`, `tests/forge/workflows/test_supply.py` and `CHANGELOG.md`.

- **Local checks and hosted CI:** every gate runs the new releases. The GitHub jobs install uv through `setup-uv`
  v10.4.0 and the GitLab Python jobs run the 0.13.10 images.
- **Publication, installation and runtime:** the next release's two assets bundle the moved runtime dependencies
  (`certifi`, `cyclopts` and `filelock`), and the Linux asset is built in the rebuilt release image. Installation and
  the running proxy do not change until that release is installed.
- **Non-goals:** the ETHOS pin, and narrowing support to Python 3.14 only (dropping 3.12 and 3.13), which follow ETHOS
  0.2.0-beta.13 in their own Changes; Python 3.15; the release image's Debian release; a declared CUE language version;
  releases younger than the 24-hour age on the day of the reading.
