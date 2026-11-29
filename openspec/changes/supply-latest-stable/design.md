# Supply chain at its latest stable releases

## Context

- `.config/mise/config.toml` declares the release age once, 24 hours. `mise run fix` fills uv's, npm's and Renovate's
  settings from it.
- The pins live in one declaration per ecosystem: `pyproject.toml` for Python, `package.json` for Node tools,
  `.config/mise/config.toml` for tools, and the CUE sources under `.config/ci/` for Actions and CI images. The Forge
  workflows are rendered from the CUE sources by `tools/ci/project.py`, and governance refuses a projection that
  differs from its rendering.
- Governance checks the CUE sources with `cue fmt --check` and `cue vet` from the locked CUE.
- No ETHOS command reads this repository's CUE pin. ETHOS compiles its shipped model with its own CUE, and this
  repository declares no ETHOS CI projection (ETHOS 仓库纳管, relayed on 2026-11-29 from ETHOS's
  `adapters/projections/cue.py`).

## Goals / Non-Goals

The goal and non-goals are the proposal's.

## Decisions

### D1. Latest stable release at the release age, read from each registry

Each pin takes the highest stable release that was at least 24 hours and 30 minutes old when it was read: the
release age plus Renovate's buffer. The candidates were read on 2026-11-29 at 08:07Z from PyPI, npm, nodejs.org,
python.org and GitHub Releases. Renovate's own lookup could not serve: without a GitHub credential it reached
GitHub's rate limit, and this Change passes it none.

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

The other pins are at their latest stable release: Node 26.13.1, the latest LTS line; Python 3.14.10; npm 12.2.3;
OpenSpec 2.2.0; Prettier 3.10.1; Mise 2026.11.14; Taplo, gitleaks, actionlint, ShellCheck and lychee; and the other
GitHub Actions. Three releases were younger than the age at the reading: `ty` 0.0.113, Renovate 45.4.0 and
`jdx/mise-action` v5.4.0. They wait for the next move.

### D2. Images and Actions keep immutable revisions

Each Action is pinned by the commit its tag names, and each image by its registry digest, read on 2026-11-29:
`setup-uv` v10.4.0 is `1db35dd8`, the uv images are `0.13.10-python3.12-trixie-slim` and
`0.13.10-python3.14-trixie-slim`, and Renovate is `45.3.2`. The Mise image's tag still names the same digest. The
release image's tag `python:3.14.10-bookworm` names a rebuilt digest, which this Change takes. It keeps Debian
bookworm: the release asset's C library floor follows that image, and moving it is a compatibility decision of its
own.

### D3. CUE 0.18.0: job templates become hidden fields

CUE 0.18.0 changes the language in places (strict embedding with `...`, postfix aliases, exact arithmetic,
closedness) and enables its rewritten formatter by default. Under its closedness rule, a value selected through a
definition stays closed, inside a `for` comprehension too. The CI model builds every job from such a value: GitLab's
`#productJobs` gain their runner tags, rules and the repository's uv variables, and the GitHub jobs taken from
`#SourceJobs`, `#NativeJobs`, `#ReleaseJobs` and `#AdmissionJobs` gain the uv environment. CUE 0.18.0 refused all of
them with `field not allowed`. Its release notes name the remedy for values meant as data to build on: declare them
as regular or hidden fields. The templates are now the hidden fields `_productJobs`, `_sourceJobs`, `_nativeJobs`,
`_releaseJobs`, `_admissionJobs` and `_jobs`, and the test that renders the source jobs names `_sourceJobs`. A
governance test that moves the macOS runner tags matched their field text exactly; it now allows the new formatter's
alignment after the colon.

The move holds because `cue vet` passes, the sources are in the new formatter's layout, and every projection renders
byte-identical to its tracked file except for the pins of D1 and D2.

Alternative: keep the definitions and open each one with `...`. Rejected, because the nested `variables` and `env`
structs would each need their own ellipsis, and the release notes recommend hidden fields for this use.

### D4. Renovate 45

Renovate 45's breaking changes are onboarding with `config:recommended`, new `minimatch` and `glob` majors, newer
tools in the full image, a Node floor and pnpm security exclusions. The repository's runs set onboarding off, its
`includePaths` are plain file paths, and it uses no pnpm. `mise run dependencies:check` validates the policy with the
new image.

### D5. Locks resolved again under the release age

uv resolves `uv.lock` again with `--upgrade` under `exclude-newer = "24 hours"`, which also moves six packages that
only the lock pins. npm resolves `package-lock.json` again with scripts ignored under its one-day `min-release-age`.
It moves 19 packages and the nested copy of `chalk`, all from `registry.npmjs.org` with an integrity hash and none with an install script, and
reports no advisory. `mute-stream` goes from 4.0.0 to 3.0.0, because `@inquirer/core` 12.1.1 declares `^3.0.0`. Mise
writes `mise.lock` for uv and CUE on every declared platform.

## Risks / Trade-offs

- **Lint and type findings from new tool releases.** `ruff` and `ty` releases may report new findings; they are
  fixed in this Change or the move of that tool waits.
- **The release asset changes.** The next release bundles new runtime dependencies and a rebuilt base image. The
  release journey and its compatibility tests prove it before publication.
