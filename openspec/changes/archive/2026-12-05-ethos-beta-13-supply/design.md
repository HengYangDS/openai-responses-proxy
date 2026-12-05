# ETHOS 0.2.0-beta.13 and the supply chain at its latest stable releases

## Context

- The ETHOS pin is ETHOS's own form, `"github:HengYangDS/ethos" = "<version>"` with `locked_verify_provenance`, written
  by `ethos lane repair-paradigm --pin` from the release that it names and locked by `mise lock` (Change
  `ethos-release-pin`, 2026-11-28). Where a repository has a runtime selection, every ETHOS command except
  `hook install` and `release accept` runs in the selected runtime, so the successor is selected first.
- 0.2.0-beta.13's notes name what an adopter meets at its bind: ETHOS supports macOS and Linux only, and a pin or
  lock that lists Windows rows must lose them; each governed repository declares its own Python version; the
  package requires uv 0.13.10 or later; its CI model pins `jdx/mise-action` v5.3.0. This repository's lock lists no
  Windows platform, its uv is 0.13.10, and its workflows are rendered from its own CUE model, which no ETHOS command
  reads (`.config/checks/ci-projection/policy.toml` is absent). Its Python version is already its own declaration:
  `requires-python = ">=3.12,<3.15"` in `pyproject.toml` and `target-version = "py312"` in
  `.config/checks/ruff/ruff.toml`, which the Python 3.14 Change moves.
- The notes say that the embedded OpenSpec CLI moves to 2.2.0. The published macOS archive embeds 2.3.0: its
  `ethos/resources/package.json` and the bundled `@fission-ai/openspec` package both read 2.3.0, and
  `ethos --version` reports `OpenSpec 2.3.0`.
- Under 0.2.0-beta.12 every full proof reported `gate_provider_legacy_name` notes for the two Python gates, which name
  their provider by module (`ethos.adapters.gates.python_quality:static_report` and `:behavior_report`).
  0.2.0-beta.13 still emits the note (`adapters/gates/verification.py`), and its catalog maps those names to
  `provider.python-static` and `provider.python-behavior` (`contracts/gate-providers.toml`). The notes for
  `docs-registry` and `schemas` come from gates that ETHOS ships, not from this repository.
- The release age is declared once, 24 hours, in `.config/mise/config.toml`. The supply pins live in one declaration
  per ecosystem: `pyproject.toml`, `package.json`, `.config/mise/config.toml`, and the CUE sources for Actions and CI
  images, from which `tools/ci/project.py` renders the three Forge files.
- Every mise task runs Python tools with `uv run --locked --no-sync`, so a task never repairs the environment and
  never notices that it differs from the lock. Repository governance runs `mise run workflow-check`, which reaches
  `workflow-supply` (`tools/quality/governance.py`), on both Forges; GitLab's two governance jobs sync only the
  `quality` group, GitHub's syncs every group. `uv sync --locked --check` reports the difference without writing
  (uv 0.13.10: "Would make no changes" on a current environment).

## Goals / Non-Goals

The goals and non-goals are the proposal's.

## Decisions

### D1. Bind 0.2.0-beta.13 as 0.2.0-beta.12 was bound

In the lane, 0.2.0-beta.13's `ethos hook install --runtime <its runtime> --reason <text>` selects the release; its
`ethos lane repair-paradigm --pin` writes the pin; `mise lock github:HengYangDS/ethos` records the archives. The
archive was installed by Mise from the lock, which verified its attestation, and its checksum equals the release's
`SHA256SUMS`. ETHOS's pin moves only this way (`ethos-release-pin` D2), so Renovate's release age does not apply to
it. 0.2.0-beta.12 was bound the same way about 13 hours after its publication (published 2026-11-27 at 17:19Z,
bound in `80f583af` on 2026-11-28).

The two Python gates declare `provider.python-static` and `provider.python-behavior`. Both releases resolve the IDs,
and the note leaves the proof's events.

The embedded OpenSpec of 2.3.0 is recorded here as read and was reported by message to the maintainers of ETHOS's
repository on 2026-12-05; no issue was opened. This repository's own OpenSpec moves to 2.3.0 by D2, so the two
agree.

### D2. Latest stable release at the release age, read from each registry

Each pin takes the highest stable release that was at least 24 hours and 30 minutes old when it was read: the release
age plus Renovate's buffer, as in `supply-latest-stable` D1. The candidates were read on 2026-12-04 at 16:37Z from
PyPI, npm, nodejs.org, python.org and GitHub Releases, through the host's `gh` login for GitHub. Twelve pins were
behind:

| Pin                    | From       | To        | Published  |
| ---------------------- | ---------- | --------- | ---------- |
| `cyclopts`             | 5.5.3      | 5.7.1     | 2026-12-03 |
| `coverage`             | 7.17.5     | 7.18.0    | 2026-11-29 |
| `ty`                   | 0.0.112    | 1.1.0     | 2026-12-03 |
| uv                     | 0.13.10    | 0.13.12   | 2026-12-01 |
| `@fission-ai/openspec` | 2.2.0      | 2.3.0     | 2026-12-02 |
| `prettier`             | 3.10.1     | 3.10.2    | 2026-12-03 |
| `astral-sh/setup-uv`   | v10.4.0    | v10.4.2   | 2026-12-03 |
| `jdx/mise-action`      | v5.3.0     | v5.5.0    | 2026-12-01 |
| Mise (GitLab image)    | 2026.11.14 | 2026.12.2 | 2026-12-03 |
| ShellCheck             | 0.11.0     | 0.12.0    | 2026-12-03 |
| Renovate image         | 45.3.2     | 45.14.1   | 2026-12-03 |
| Node                   | 26.13.1    | 26.14.0   | 2026-11-30 |

The other pins were at their latest stable release: the Python pins `certifi`, `filelock`, `psutil`, `rich`,
`deptry`, `hatchling` (also the build system), `nox`, `pyflakes`, `pyperf`, `pytest`, `pytest-mock`,
`pytest-reportlog`, `pytest-subtests`, `pyyaml`, `ruff`, `vulture` and `pyinstaller`; npm 12.2.3; Python 3.14.10, the
latest release of the 3.14 line (the reading covered only that line, since the owner's policy leaves 3.15 out);
CUE, Taplo, gitleaks, actionlint and lychee; the other GitHub Actions. The release image's tag
`python:3.14.10-bookworm` still names the pinned digest.

The newest release of four pins was younger than the age at the reading: `cyclopts` 5.7.2, uv 0.13.13, Mise
2026.12.3 and Renovate 45.15.1. They wait for the next move.

### D3. Immutable revisions

Each Action is pinned by the commit that its tag names and each image by its registry digest, read on 2026-12-04:
`setup-uv` v10.4.2 is `36300bab`, `mise-action` v5.5.0 is `7e2b3c3d`, the GitLab Mise image
`2026.12.2-debian` is `815eaa02`, the uv images `0.13.12-python3.12-trixie-slim` and
`0.13.12-python3.14-trixie-slim` are `e887a80d` and `43543ac0`, and Renovate `45.14.1` is `31c4c39e`. Reading the
current pins the same way returned the pinned digests and commit.

### D4. Mise: the image moves, the floor stays

GitHub's `mise-action` installs the Mise that the GitLab image's tag names, so both hosted peers move to 2026.12.2
together. `min_version` is the oldest Mise that any runner runs and stays 2026.11.14, the Mise installed on the GitLab
macOS runner (read on 2026-11-28); that runner's software belongs to its host, not to this Change.

### D5. Deliberate admission of the pre-1.0 and major moves

`ty` crosses 1.0, from 0.0.112 to 1.1.0; uv and ShellCheck are pre-1.0; Renovate and Node move within their majors.
This Change, its review and its proof are their admission: the quality session must pass with `ty` 1.1.0 on the lane
head, and `mise run dependencies:check` and `dependencies:inspect` with Renovate 45.14.1. `cyclopts` is the one
runtime dependency that moves, within major 5, and the CLI tests exercise it.

### D6. Locks resolved again under the release age

uv resolves `uv.lock` again with `--upgrade` under `exclude-newer = "24 hours"`; npm resolves `package-lock.json` with
scripts ignored under its one-day `min-release-age`; Mise writes `mise.lock` for the moved tools on every declared
platform. The packages that only a lock pins move with them: in uv's lock `python-discovery` 1.9.9, a dependency of
Nox, so no runtime package besides `cyclopts` moves; in npm's, among others, `cross-spawn` 7.0.6 to 7.1.2 and `skills`
1.8.1 to 1.9.0, both pinned exactly by OpenSpec 2.3.0.

**Node on linux-arm64-musl builds from source.** Node's musl archives come from its unofficial builds, which publish
none for 26.14.0 on ARM64: the archive returned HTTP 404 on 2026-12-05, while 26.13.1's returns 200, and the x64 musl
archive of 26.14.0 exists. Mise therefore locks the source archive with `install = "source"` for that one row. No CI
job, release or proof runs on linux-arm64-musl; a developer there compiles Node at install. The next supply move
locks Node again and takes the archive once it is published. Holding Node at 26.13.1 for a platform that nothing runs
was the alternative; it would keep every other platform behind.

**npm advisories.** `npm audit --package-lock-only` on the base reported four packages: `cross-spawn` 7.0.6 as
critical (GHSA-ghv9-86vm-4v8m critical, GHSA-m6qr-m48x-3xhh high), OpenSpec 2.2.0 as critical through it and through
`skills`, and `skills` and `tar` 7.5.24 as high, with nineteen advisories against that tar. After the move it reports
three: `tar` 7.5.24 with the same nineteen, and OpenSpec 2.3.0 and `skills` 1.9.0 as high through it. Every tar
through 8.0.1 is named (GHSA-7c32-79xj-j3jp covers versions below 8.0.2; GHSA-25mm-r35j-6hgm among the others), and
`skills` 1.9.0 still declares `tar ^7.5.22`.

Decision, taken on 2026-12-02 by this repository's maintaining agent under the owner's delegation and kept here: no
override of `tar`. Reason: the repository runs OpenSpec only as `openspec validate`, which takes only
`getSupportedAgents` from `skills` and never calls `installSkills`, so no tar extraction runs; tar 8 is a rewrite
whose `ReadEntry` is no longer a stream, and `skills` declares tar 7. ETHOS 0.2.0-beta.13 overrides tar to 8.0.4 in
its own runtime and reports that, with the options that `skills` passes, tar 8.0.4 extracts a test archive as 7.5.24
does, and that GHSA-25mm-r35j-6hgm concerns synchronous extraction while `skills` extracts asynchronously; that
override does not reach this repository's npm graph. Scope: this repository's development tools; no release asset
contains them. Review: the maintainer reads it again at each supply move, and takes the override, or the upstream
range, when `skills` or OpenSpec admits tar 8.0.2 or later, or at once if an advisory names a path that
`openspec validate` runs.

### D7. Developer tasks check the environment against the lock

A task `environment` runs `uv sync --locked --check --all-groups` with the declared Python and fails when the
checkout's environment differs from `uv.lock`, or the lock from `pyproject.toml`; its message names
`mise run fix` for a changed `pyproject.toml` and `mise run bootstrap`, after uv's own error. The developer tasks that
run Python tools from the environment, `quick`, `check`, `native` and `release`, depend on it. The check reads the
environment and the lock and writes nothing.

Three tasks stay outside. `fix` refreshes the lock itself. `workflow-supply` and `workflow-check` are what repository
governance runs on both Forges, and GitLab's governance jobs sync only the `quality` group, so an all-groups check
there would refuse every such job (found in review; the first draft made `workflow-supply` depend on the check).
`bootstrap` reaches only `workflow-supply`. A Forge job installs its own environment in the job, so the gap that the
check closes, an environment left behind by an earlier lock, exists only in a developer's checkout.

The test derives the developer tasks from the task graph, every task whose command runs `uv run`, and requires that
the tasks outside cannot reach the check through `depends` or `mise run`.

Alternatives:

- **`uv run` without `--no-sync`**: every task would repair the environment silently, writing into a checkout during
  a check. Rejected.
- **Sync every group in GitLab's governance jobs** so that the workflow tasks could depend on the check: it widens two
  Forge jobs to install the release group that they never use, to run a check that a fresh job cannot fail.
  Rejected.
- **A check inside each ETHOS gate**: the full proof runs in a freshly bootstrapped lane, and the profile's gates are
  ETHOS's contract with this repository; the gap seen on 2026-12-01 was in the root checkout's own tasks. Left out;
  the gate commands are where it would join.

## Risks / Trade-offs

- **New tool releases.** `ty` 1.1.0 and ShellCheck 0.12.0 may report findings that their predecessors did not; the
  quality session and governance on the lane head decide.
- **Hosted-only supply.** `setup-uv` v10.4.2, `mise-action` v5.5.0, the Mise and uv GitLab images run only in hosted
  CI, so the local proof does not exercise them. The proposal's GitHub pull request and the GitLab `dev` pipeline do,
  before the move counts as landed.
- **The release assets change.** The next release bundles `cyclopts` 5.7.1; the release journey and its compatibility
  tests prove it before publication.
- **ETHOS governs every lane.** The selection is Git-common, so the root checkout and every lane of this repository
  run 0.2.0-beta.13 from the selection on; its notes report no new required gap for the trees it read.
