## Why

Every release from 7.0.0 to 8.0.1 reached its Forges through maintainer scripts kept outside this repository. They
did three things that the repository's own commands do not: they refused to publish until the tag's hosted CI had
passed on the release commit, they took the signed bundle from the GitHub tag run's `release-assets` artifact, and
they recorded the installed state before and after an upgrade. The repository owns its release procedure, so the
first two checks belong in its publication commands, and the scripts can then be retired.

The third needs no new code: `openai-responses-proxy install --json` and `status --json` already report the
installed state. A fourth script read the CA store of an installed payload to confirm that the emSign ECC Root CA -
G3 is absent; the exact `certifi` pin in `pyproject.toml` and `uv.lock`, under the dependency policy, already owns
that fact.

## What Changes

- GitHub and GitLab publication each write nothing to their Forge until that Forge's tag CI for the exact release
  commit has passed every declared required job. Each Forge's observer keeps one definition of those jobs, which
  hosted verification already uses. The check reads once and does not wait for a running CI.
- GitLab publication takes the release commit, which the dual command already supplies, so that its tag pipeline
  and tag are bound to that commit.
- Both publishers refuse a signed bundle of another version than the tag before they write anything; before, only
  the later read-back with `verify` noticed.
- A new `bundle` command takes the signed bundle from the one successful GitHub tag run of the release commit,
  verifies it against the release asset trust and the tag's version, and only then places it in a new directory. The
  artifact is kept for seven days after the tag run.
- Forge operations describes the maintainer's sequence from a published tag to an installed release with the
  repository's commands only: `bundle`, `both` (or one provider command for one-sided publication), `verify`, then
  `openai-responses-proxy install` and `status`.

No behavior of the installed product changes, and nothing is breaking for a user. A maintainer who runs the GitLab
provider command directly must now pass `--commit-oid`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: publication starts from the tag's verified hosted evidence.

## Impact

- `tools/release/publication`: both observers, both publishers and the command tree; the bundle verifier in
  `tools/release/artifact` gains an optional expected version.
- `tests/release/publication`, `tests/release/artifact` and `tests/forge/workflows`.
- `docs/operations/forge-operations.md` and `CHANGELOG.md`.

Out of scope: CI workflows and their jobs, bundle assembly and signing, the installer, capture of installed-state
evidence, and how a maintainer stores the GitLab credential. Local proof covers the commands with fake Forge
transports; the first real use is the next release, which needs the owner's word.
