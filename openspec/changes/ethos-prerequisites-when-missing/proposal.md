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
image already lists among its software (Git and OpenSSH client), so commit admission depends on
the availability of sources it never uses.

## What Changes

- Commit admission provides ETHOS's Linux prerequisites (`git`, `libatomic1`, `openssh-client`)
  with one command, owned once in the CUE model and projected to both peers: it asks dpkg which of
  them are installed, and only when some are missing does it refresh the package lists and install
  exactly those. An image that carries all three contacts no package source.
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
package cannot be provided.

## Impact

`.config/ci/graph/proof.cue`, the two peer models, their two projections, and the workflow tests
(`tests/forge/workflows/`: `test_supply.py`, `fixtures.py` and the new
`test_ethos_prerequisites.py`). No source, dependency, release asset or published artifact
changes. Out of scope: GitLab's Python jobs, which refresh only the Debian sources of their own
images, and the release and Windows jobs, which do not run apt.
