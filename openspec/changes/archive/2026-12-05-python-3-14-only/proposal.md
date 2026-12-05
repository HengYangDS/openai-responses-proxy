## Why

The owner's version policy of 2026-11-26 says that every ETHOS-governed repository other than ETHOS, dmgr and
di-effect supports Python 3.14 only, each moving through its own Change. This repository still supports 3.12, 3.13
and 3.14: its static analysis targets 3.12, its coverage runs on 3.12, and both Forges run a compatibility job for each
of the three minors. ETHOS 0.2.0-beta.13, which this repository binds in the Change `ethos-beta-13-supply`, lets each
governed repository declare its own Python version, which the move needed.

## What Changes

- The CUE runtime matrix declares Python 3.14 alone, so `.config/ci/python-versions`, both Forge workflows and the Nox
  sessions follow: static analysis and coverage run on 3.14, and each Forge runs one compatibility job per platform.
- `pyproject.toml` requires Python `>=3.14,<3.15`, the Ruff carrier targets `py314`, ty checks 3.14 semantics, and uv
  resolves `uv.lock` again for that range.
- The ETHOS proof's Python gates name the 3.14 sessions; the behavior gate runs `coverage` alone, as Nox's `full` does
  once no other minor remains.
- GitLab declares one uv image per supported minor and reads its floor and latest images from that declaration.
- The Ruff exception `PTH110`, whose only reason was a Python 3.12 behavior, is removed, and its one site uses
  `Path.exists`.
- The documents that state the range follow: README, CONTRIBUTING, the release policy, the OpenSpec project context,
  the responsibilities policy and the Renovate rule's description.
- `CHANGELOG.md` records the change under Unreleased.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ci-diagnostics`: the supported-matrix scenario of "Python compatibility and native release prove distinct facts"
  names every supported minor instead of three.
- `product-interface`: the fresh-clone scenario of "Repository-owned development environment" names the declared
  matrix instead of three minors.
- `release-governance`: the reviewed-source-change scenario of "Validation follows authorization and lifecycle state"
  names a node per supported minor instead of three.

## Impact

- **Users:** a release built from this source runs on the Python 3.14 that its native assets bundle, as before; the
  wheel no longer installs on Python 3.12 or 3.13. No release is made by this Change.
- **Contributors and CI:** fewer jobs on both Forges and a shorter proof. `.config/ci/graph/proof.cue`,
  `.config/ci/peers/gitlab/pipeline.cue`, the two Forge projections, `noxfile.py`, `.ethos/profile.toml`,
  `pyproject.toml`, `uv.lock`, `.config/checks/ruff/ruff.toml`, the tests that bind the matrix, and the documents
  above.
- **Non-goals:** Python 3.15, which the policy leaves out; the release runtime, already 3.14.10; ETHOS's own Python
  range, which ETHOS owns.
