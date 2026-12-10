# Proposal

## Why

The 2026-12-10 close refresh moved Python to 3.14.11 and returned it to 3.14.10 the same day: the release jobs
take their interpreter from the pinned uv image, which shipped 3.14.10, and uv 0.13.13 had no
`cpython-3.14.11` build for `linux-aarch64`. Both pins are still declared held — `python` at the development
runtime and `python-release-image` at the release image — in `.config/checks/supply/policy.toml`.

Each hold names the release that lifts it, and both have arrived. The uv 0.13.14 `python3.14-trixie-slim` image
carries Python 3.14.11 as its own interpreter (`PYTHON_VERSION=3.14.11`, with the same `PYTHON_SHA256` as
`python:3.14.11-bookworm`), so a release job needs no download to run the admitted version.
python-build-standalone's 20261210 release publishes
`cpython-3.14.11+20261210-aarch64-unknown-linux-gnu-install_only.tar.gz`, so the download the other reason
named also exists. uv 0.13.14 and its image pass the repository's release age at 2026-12-11T15:17:38Z.

While the holds stand, the release runtime is one patch behind the interpreter the supply admits, and the hold
table reads as a decision rather than as a wait.

## What Changes

- Remove both entries from `.config/checks/supply/policy.toml` `[hold]`. The table and the mechanism stay;
  nothing is held.
- Move Python to 3.14.11 where it is declared: `[tools] python` in `.config/mise/config.toml` and
  `#ReleaseRuntime.linuxImage` in `.config/ci/graph/toolchains.cue`, pinned to the index digest the
  `python:3.14.11-bookworm` tag resolves to.
- Move uv to 0.13.14 with its image: `[tools] uv`, `.config/mise/uv.toml` `required-version`, and
  `_uvPythonImages."3.14"` in `.config/ci/peers/gitlab/pipeline.cue`, pinned to the
  `0.13.14-python3.14-trixie-slim` index digest.
- Regenerate what those declarations project: `mise lock python uv` and `python -m tools.ci.project --write`
  rewrite `.config/mise/mise.lock`, `.config/mise/python-release`, `.config/ci/linux-release-image`,
  `.gitlab-ci.yml` and both GitHub workflows.
- Apply what the close refresh finds due: Renovate 45.24.7 to 45.25.2 at its index digest, and the `uv.lock`
  move `uv lock` applies under the declared age.
- Compare a supply reading's time with a Change's creation instead of comparing dates. The check as it
  stood demanded a reading from the future for any Change opened before its local day's UTC counterpart,
  so this Change could not satisfy it: `supply.gaps()` now reports `supply_reading_predates` only when the
  reading is provably earlier than the creation's earliest instant.
- Rewrite `docs/evidence/supply-reading.json` and record the moves in `CHANGELOG.md` `[Unreleased]`.

**BREAKING**: none. The command line, the configuration surface and the supported Python line do not change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `release-governance` already states this work: "Every Change SHALL read its declared supply inputs
before it is archived and move each pin to its newest stable release that has passed the release age", and its
scenario "A pin's admitted release cannot run" already owns the hold and its removal. This Change applies those
requirements and changes no behaviour the specification describes; `.openspec.yaml` sets `skip_specs: true`.

## Impact

- **Runtime.** Every release job's interpreter moves from 3.14.10 to 3.14.11, and a native asset built on it
  differs from the 8.0.5 asset, which embeds its interpreter version. `.config/ci/python-versions` stays `3.14`
  and `pyproject.toml` keeps `requires-python = ">=3.14,<3.15"`.
- **CI.** `.gitlab-ci.yml` and both GitHub workflows are projections of the CUE graph; no job is added, removed
  or renamed. `verify-python` installs the line `3.14` from python-build-standalone, which this pin does not
  address; `verify-python-quality` runs inside the floor image and therefore moves with it.
- **Supply.** The two holds leave, and the reading records moved pins instead of held ones. The check that
  binds a reading to an active Change compares instants rather than dates, which is a behaviour change in
  `tools/quality/supply.py` and the repository check that runs it.
- **Acceptance.** `mise run release` proves the release session accepts an asset on the moved runtime, and the
  GitLab `dev` pipeline's `verify-performance-accepted` is the hosted acceptance this Change rests on.
- **Out of scope.** No release, installation or service lifecycle. The supply read still has no command in the
  repository's check graph — a test checks the recorded reading, nothing produces it — and the reading's JSON
  layout still has no declared formatter owner. Both are recorded here, neither is fixed here.
