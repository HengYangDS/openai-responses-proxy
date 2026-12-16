# Proposal

## Why

On 2026-12-16 the owner decided that this repository publishes to one Forge,
GitHub. The local `gitlab` remote was removed, and the GitLab dev push queued at
15:02:26 was withdrawn before it entered the host queue, so GitLab dev still
stands at `aefb072e` and no pipeline runs there any more.

The repository has not followed that decision. `.ethos/release.toml` still
declares a GitLab publication peer, `.config/ci` still projects `.gitlab-ci.yml`,
`tools/release/publication/gitlab/` still publishes Releases, and
`tools/release/publication/evaluator.py` requires GitLab and GitHub evidence to
be equal before it will report `verified`. v8.0.10 was tagged (`bc138f77` on
`976d479f`) and its tag published on GitHub alone; its publication proof cannot
exist until this Change makes verification work on the peers the repository
declares.

## What Changes

- One publication peer: `.ethos/release.toml` names GitHub and nothing else.
- Verification works on the declared peers. `evaluator.evaluate` takes the forge
  evidence it is given (at least one, each complete), `verification.verify` reads
  one Forge, and `verify` names GitHub alone. `tag_object_equal`, `commit_equal`,
  `tree_equal`, `assets_equal` and `trust_anchor_equal` leave the result: with one
  peer there is nothing to compare, and a field that always read true would claim
  a property the repository no longer has.
- The GitLab publication adapter (`tools/release/publication/gitlab/`), its
  credential handling, and the `gitlab` and `both` publication commands go.
  `git.collect` refuses any provider other than GitHub.
- The GitLab CI projection leaves the CUE graph: `.gitlab-ci.yml`,
  `.config/ci/peers/gitlab/`, its retained step, its runner entry and its platform
  runners. `#Toolchains.miseVersion` becomes a declared literal instead of being
  parsed from the GitLab image tag, and `tools/quality/supply.py` reads that
  literal.
- `tools/ci/project.py`, `tools/quality/governance.py`,
  `tools/release/metadata.py` and the check policies stop reading GitLab surfaces;
  the GitHub workflow already runs the release metadata and tag checks the GitLab
  pipeline used to run.
- `VERSION` becomes 8.0.11 and the Changelog records the removal.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the repository declares one publication peer, and every
  release obligation — bundle inventory, publication proof, CI projection,
  restartable publication — is stated over the declared peers instead of a fixed
  GitLab and GitHub pair.

## Impact

- Publication code under `tools/release/publication/`, its tests, the CUE CI
  graph and the check policies under `.config/checks/`. The `verify` command no
  longer accepts `--gitlab-*` inputs, and its result schema moves to
  `schema_version` 2 without the five cross-peer comparison fields.
- Consumers of publication evidence: `tools/forge/audit.py`, the release
  metadata check and the workflows that read `verify` output. Installation is
  unaffected — it admits an archive through its signed checksum inventory and
  never consults publication evidence.
- 8.0.10's publication proof is read back with this Change's verifier once it
  lands; the archived `release-8-0-10` tasks are left as history.
- Deleting the GitLab project itself stays out of scope: it is a remote act on
  another system and needs its own confirmation.
