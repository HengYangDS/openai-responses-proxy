## Why

ETHOS 0.2.0-beta.13 was published on 2026-12-04 at 16:27Z. The owner asked on 2026-11-29 that this repository bind
it once it is published, and on 2026-12-05 that its supply chain move to the latest stable releases. A registry
reading on 2026-12-04 at 16:37Z found twelve pins behind their latest stable release at the repository's 24-hour
release age. Separately, the mise tasks run Python tools from the checkout's environment without checking it against
`uv.lock`. The root checkout's environment kept `certifi` 2026.10.23 from the landing of 2026-11-29, which moved the
lock to 2026.11.20, until a manual bootstrap on 2026-12-01.

## What Changes

- The ETHOS pin moves from 0.2.0-beta.12 to 0.2.0-beta.13 through `ethos lane repair-paradigm --pin`, and
  `.config/mise/mise.lock` records the new archives with their attestation provenance. The two Python gates in
  `.ethos/profile.toml` name their providers by catalog ID, `provider.python-static` and `provider.python-behavior`,
  instead of the legacy module names that ETHOS reports as `gate_provider_legacy_name`.
- Python: the runtime dependency `cyclopts` moves to 5.7.1, and the quality tools `coverage` to 7.18.0 and `ty` to
  1.1.0. uv resolves `uv.lock` again under its release age.
- uv moves to 0.13.12 with its required version, the two GitLab uv images and `setup-uv` v10.4.2.
- Node moves to 26.14.0, ShellCheck to 0.12.0, OpenSpec to 2.3.0 and Prettier to 3.10.2; npm resolves its lock again.
- GitHub's `jdx/mise-action` moves to v5.5.0, and the GitLab Mise image to 2026.12.2; GitHub installs the Mise that
  the image carries. The oldest accepted Mise stays 2026.11.14, the Mise of the GitLab macOS runner.
- The Renovate image of the local dependency-policy tasks moves to 45.14.1.
- The developer tasks `quick`, `check`, `native` and `release` first check the checkout's environment against
  `uv.lock` and stop when they differ, naming `mise run fix` and `mise run bootstrap`. Forge governance does not run
  the check.
- `CHANGELOG.md` records the move under Unreleased.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ci-diagnostics`: an added requirement, "Developer tasks refuse an environment that differs from the lock".

The supply moves need no spec change: the `ci-diagnostics` requirement "Supply-chain pins are current and
reproducible" and the `release-governance` requirement "Dependency updates follow release age and kind" already ask
for current stable releases at the release age, through one declaration per ecosystem, with deliberate admission of
toolchains, Actions, images and pre-1.0 or major versions. This Change applies them.

## Impact

`.config/mise/config.toml`, `.config/mise/mise.lock`, `.config/mise/uv.toml`, `pyproject.toml`, `uv.lock`,
`package.json`, `package-lock.json`, `.config/ci/graph/toolchains.cue`, `.config/ci/peers/gitlab/pipeline.cue`, the
two Forge projections that change with them (`.github/workflows/verify.yml` and `.gitlab-ci.yml`),
`.ethos/profile.toml`, `tests/quality/test_verification.py`, `CHANGELOG.md` and `CONTRIBUTING.md`.

- **Governance:** every ETHOS command of this repository, its lanes and hosted commit admission run 0.2.0-beta.13.
- **Local checks and hosted CI:** every gate runs the new releases.
- **Publication, installation and runtime:** the next release's assets bundle `cyclopts` 5.7.1; no other package of the
  runtime closure moves. Installation and the running proxy do not change until that release is installed.
- **Non-goals:** narrowing support to Python 3.14 only, which follows in its own Change; Python 3.15, which the
  owner's version policy of 2026-11-26 leaves out; releases younger than the age on the day of the reading; the Mise
  of the GitLab macOS runner, which its host owns.
