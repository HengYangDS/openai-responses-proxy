# Supply chain at its latest stable releases

## Context

- `.config/mise/config.toml` declares the release age once, 24 hours. `mise run fix` fills uv's, npm's and Renovate's
  settings from it.
- The pins live in one declaration per ecosystem: `pyproject.toml` for Python, `package.json` for Node tools,
  `.config/mise/config.toml` for tools, and the CUE sources under `.config/ci/` for Actions and CI images. The Forge
  workflows are rendered from the CUE sources by `tools/ci/project.py`, and governance refuses a projection that
  differs from its rendering.
- Governance checks the CUE sources with `cue fmt --check` and `cue vet` from the locked CUE.
- No ETHOS command reads this repository's CUE pin. In ETHOS 0.2.0-beta.12, `adapters/projections/cue.py` compiles
  ETHOS's shipped model with ETHOS's own CUE and reads a repository's locked CUE only for a CI projection that the
  repository declares in `.config/checks/ci-projection/policy.toml`. This repository has no such file, and
  `.ethos/profile.toml` names no CUE.
- Two native assets are built: the macOS asset on GitHub's macOS runner with `actions/setup-python`, and the Linux
  asset inside the release image `.config/ci/linux-release-image`.

## Goals / Non-Goals

The goal and non-goals are the proposal's.

## Decisions

### D1. Latest stable release at the release age, read from each registry

Each pin takes the highest stable release that was at least 24 hours and 30 minutes old when it was read: the
release age plus Renovate's buffer. The candidates were read on 2026-11-29 at 08:07Z from PyPI, npm, nodejs.org,
python.org and GitHub Releases. Renovate's own lookup could not serve: without a GitHub credential it reached
GitHub's rate limit, and this Change passes it none. Eleven pins were behind:

| Pin                  | From       | To         | Published  |
| -------------------- | ---------- | ---------- | ---------- |
| `certifi`            | 2026.10.23 | 2026.11.20 | 2026-11-20 |
| `cyclopts`           | 5.5.1      | 5.5.3      | 2026-11-24 |
| `filelock`           | 4.2.10     | 4.3.2      | 2026-11-27 |
| `coverage`           | 7.17.3     | 7.17.5     | 2026-11-23 |
| `pyyaml`             | 6.0.3      | 6.0.4      | 2026-11-20 |
| `ruff`               | 0.17.5     | 0.17.6     | 2026-11-19 |
| `ty`                 | 0.0.104    | 0.0.112    | 2026-11-26 |
| uv                   | 0.13.8     | 0.13.10    | 2026-11-24 |
| `astral-sh/setup-uv` | v10.3.3    | v10.4.0    | 2026-11-20 |
| CUE                  | 0.17.1     | 0.18.0     | 2026-11-24 |
| Renovate image       | 44.242.0   | 45.3.2     | 2026-11-27 |

Renovate 44 to 45 is a major version (D4). The other pins were at their latest stable release:

- the Python pins `psutil`, `rich`, `deptry`, `hatchling` (also the build system), `nox`, `pyflakes`, `pyperf`,
  `pytest`, `pytest-mock`, `pytest-reportlog`, `pytest-subtests`, `vulture` and `pyinstaller`;
- Node 26.13.1, the latest LTS line; Python 3.14.10; npm 12.2.3; OpenSpec 2.2.0; Prettier 3.10.1;
- Mise 2026.11.14 and its GitLab image; Taplo, gitleaks, actionlint, ShellCheck and lychee; the other GitHub Actions.

The newest release of three pins was younger than the age at the reading: `ty` 0.0.113, Renovate 45.3.3 and 45.4.0,
and `jdx/mise-action` v5.4.0. They wait for the next move.

### D2. Images and Actions keep immutable revisions

Each Action is pinned by the commit its tag names, and each image by its registry digest, read on 2026-11-29:
`setup-uv` v10.4.0 is `1db35dd8`, the uv images are `0.13.10-python3.12-trixie-slim` and
`0.13.10-python3.14-trixie-slim`, and Renovate is `45.3.2`. The Mise image's tag still names the same digest. The
release image's tag `python:3.14.10-bookworm` names a rebuilt digest, which this Change takes. It keeps Debian
bookworm: the Linux asset's C library floor follows that image, and moving it is a compatibility decision of its own.

### D3. CUE 0.18.0: job templates become hidden fields

CUE 0.18.0 changes the language in places (strict embedding with `...`, postfix aliases, exact arithmetic,
closedness) and enables its rewritten formatter by default. Under its closedness rule, a value selected through a
definition stays closed, inside a `for` comprehension too. The CI model builds every job from such a value: GitLab's
`#productJobs` gain their runner tags, rules and the repository's uv variables, and the GitHub jobs taken from
`#SourceJobs`, `#NativeJobs`, `#ReleaseJobs` and `#AdmissionJobs` gain the uv environment. CUE 0.18.0 refused all of
them with `field not allowed`. Its release notes name the remedy for values meant as data to build on: declare them
as regular or hidden fields. The templates are now the hidden fields `_productJobs`, `_sourceJobs`, `_nativeJobs`,
`_releaseJobs`, `_admissionJobs` and `_jobs`. No schema or pattern constraint was attached to them, and the model
already kept data in hidden fields such as `_miseData`, so no checking is lost.

Two tests follow. The commit-admission test rendered `#SourceJobs`; it now renders the shipped GitHub job
`githubVerify.jobs."commit-admission"`. The projection test that moves the macOS runner tags matched their field text
exactly; it now allows the new formatter's alignment after the colon and refuses a match inside a longer name.

The move holds because `cue vet` and `cue fmt --check` pass, and the tracked projections differ from the base only in
the pins of D1 and D2.

Alternative: keep the definitions and open each one with `...`. Rejected, because the nested `variables` and `env`
structs would each need their own ellipsis, and the release notes recommend hidden fields for this use.

### D4. Renovate 45

Renovate 45's breaking changes are onboarding with `config:recommended`, new `minimatch` and `glob` majors, newer
tools in the full image, a Node floor and pnpm security exclusions. The repository's runs set onboarding off, its
`includePaths` are plain file paths, and it uses no pnpm. Only the local tasks `dependencies:check` and
`dependencies:inspect` run the image; no CI job does. Both passed with 45.3.2.

### D5. Locks resolved again under the release age

uv resolves `uv.lock` again with `--upgrade` under `exclude-newer = "24 hours"`. Besides the seven pins it moves six
packages that only the lock pins: `argcomplete`, `packaging`, `platformdirs`, `python-discovery`, `tomlkit` and
`virtualenv`. Of the runtime closure, only `certifi`, `cyclopts` and `filelock` move; `packaging` moves under
PyInstaller, which builds the assets but is not bundled in them.

npm resolves `package-lock.json` again with scripts ignored under its one-day `min-release-age`, so each package takes
the newest release its range admits at that age. Eighteen packages change version, all from `registry.npmjs.org` with
an integrity hash and none with an install script, and npm reports no advisory. `mute-stream` goes down from 4.0.0 to
3.0.0, because `@inquirer/core` 12.1.1 declares `^3.0.0`. `chalk` changes only its place in the lock: OpenSpec's
6.0.1 becomes the top-level copy and `ora` keeps 5.6.2 as its own, so no consumer's `chalk` changes.

Mise writes `mise.lock` for uv and CUE on every declared platform.

## Risks / Trade-offs

- **New tool releases.** `ruff` 0.17.6 and `ty` 0.0.112 report nothing on the repository: the quality session passed
  on the lane head. uv, `ruff` and `ty` are pre-1.0 and Renovate moves a major version; this Change, its review and
  its proof are their deliberate admission.
- **Hosted-only supply.** `setup-uv` v10.4.0 and the uv 0.13.10 GitLab images run only in hosted CI, so the local
  proof does not exercise them. The proposal's GitHub pull request and the GitLab `dev` pipeline do, before the move
  counts as landed.
- **The release assets change.** The next release bundles new runtime dependencies in both assets, and the Linux
  asset is built in the rebuilt image. The release journey and its compatibility tests prove them before publication.
- **CUE semantics follow the binary.** The repository declares no CUE language version, so a CUE release can change
  the model's meaning, as 0.18.0 did. Declaring one is outside this Change.
