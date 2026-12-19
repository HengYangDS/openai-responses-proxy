# Proposal

## Why

On 2026-12-19 the owner set the positive-contract rule for every repository: a contract asserts the
complete accepted set by equality, stacked absence assertions are reverse patches, and a retired
name lives only in history. ETHOS's report-only `positive-contract` scan at `74a90a4f9` lists 28
test files and 55 lines in this repository whose negation denies a value that only history holds.

The 2026-12-16 Change `remove-gitlab-forge` removed the GitLab peer, pipeline and publication
adapter, but the active surface has not followed. `grep -rniw gitlab tests src openspec/specs
.config docs` outside archives finds 62 lines at 12:09 on 2026-12-19: the `ci-diagnostics` spec
still describes GitLab jobs, images, runners and publication as current; four other specs still
name GitLab; tests, CI retention evidence and two decision records still mention it.

## What Changes

- The 55 negated assertions become positive contracts: an equality over the complete current set
  of help text, options, files, keys, modules, commands or log events, or deletion where another
  positive assertion already covers the same fact.
- Three real boundaries stay and are declared: lifecycle source states no client-interface
  phrasing, the release trust anchor has no inherited source, and the Forge-neutral release
  metadata command accepts no Forge-selection option. Each names its refused input set in the test
  fixture and asserts over that set.
- Active specs, tests and CI evidence prose state the declared GitHub-only peer positively; GitLab
  remains only in archives, `CHANGELOG.md` and decision records.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ci-diagnostics`: hosted verification, supply pins, platform runners, release projections,
  lineage and metadata are stated for the GitHub peer the repository declares.
- `product-interface`: local product closure states the declared GitHub publication peer.
- `repository-organization`: the peer-coordinate scenario uses a fixture peer rather than GitLab.
- `evidence-layout`: Forge comparison is stated for the declared peer.
- `runtime-upgrade`: the reproducible native asset requirement states the declared Linux builder.

## Impact

- Tests under `tests/` only; no product code changes.
- Specs under `openspec/specs/`.
- CI retention evidence prose in `.config/ci/retained-steps.toml` and
  `.config/ci/peers/retention.cue`, keeping the declared digest.
