# Proposal

## Why

The GitHub dev push of `1de8c668` (run 48950989201) failed one job: `Native commit admission`
stopped at `sudo apt-get update -qq` with exit code 100, because
`https://packages.microsoft.com/ubuntu/24.04/prod` answered `403 Forbidden` and apt then reported
the repository as no longer signed. That source is preinstalled on GitHub's hosted Ubuntu image;
the job installs nothing from it. A job a runner took is a verdict
(`docs/operations/forge-operations.md`), so the dev push's `Admission` did not pass and `main`
could not be published on either Forge.

The step refreshes every package source on the image before it installs three packages that the
image already carries — the last passing admission on the same image found `git`, `libatomic1` and
`openssh-client` installed — so commit admission depends on the availability of sources it never
uses.

## What Changes

- Commit admission provides ETHOS's Linux prerequisites (`git`, `libatomic1`, `openssh-client`)
  with one command, owned once in the CUE model and projected to both peers: it asks dpkg which of
  them are installed, and only when some are missing does it refresh the package lists and install
  exactly those. An image that carries all three contacts no package source and keeps the versions
  it ships; on GitHub this stops the upgrade of `libatomic1` and the GCC 14 runtime family that the
  install performed as a side effect.
- GitHub's two steps "Refresh native ETHOS Linux prerequisite metadata" and "Install native ETHOS
  Linux prerequisites" become one step, "Provide native ETHOS Linux prerequisites"; GitLab's two
  `before_script` lines become the same command without `sudo`.
- ETHOS admits the step as operating-system glue through `.config/ci/retained-steps.toml`, a new
  projection of the same model whose digests are computed from the projected commands.
- No product behavior changes; the regenerated `.github/workflows/verify.yml` and `.gitlab-ci.yml`
  are projections of the changed model.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Commit admission keeps the same packages, the same order and the same refusal when a
package cannot be provided; where all three are installed, their versions now follow the image
(design R4).

## Impact

`.config/ci/graph/proof.cue`, the two peer models and the new `.config/ci/peers/retention.cue`,
their three projections, `tools/ci/project.py`, `CONTRIBUTING.md`, and the tests
(`tests/forge/workflows/`: `test_supply.py`, `fixtures.py` and the new
`test_ethos_prerequisites.py`; `tests/ci/test_projection.py`). No source, dependency, release asset or published artifact
changes. Out of scope: GitLab's Python jobs, which refresh only the Debian sources of their own
images, and the release and Windows jobs, which do not run apt.
