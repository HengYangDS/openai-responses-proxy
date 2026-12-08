# Proposal

## Why

ETHOS 0.2.0-beta.14 is the newest ETHOS release. It was published on GitHub at
2026-12-07T06:06:01Z, so the 24-hour release age plus Renovate's 30-minute
buffer admits it from 2026-12-08T06:36:01Z, and this repository still pins
0.2.0-beta.13. ETHOS publishes only pre-releases, which the supply reading does
not read, and the dependency policy moves ETHOS's pin by its own rule,
`ethos lane repair-paradigm --pin`, outside the close refresh. A scheduled
supply refresh at 2026-12-09 08:17 CST touches the same Mise configuration, so
this Change moves ETHOS first.

beta.14 reports one obligation for this repository that blocks nothing:
`agents-entry`, the paradigm's opening paragraph for `AGENTS.md`. Its two
breaking changes do not reach this repository: ETHOS now runs only on Python
3.14, which this repository already declares, and `ethos land --release`
derives the tag `v<VERSION>`, which is the form of every release tag here.

## What Changes

- `.config/mise/config.toml`: the ETHOS pin moves to `0.2.0-beta.14`, written
  by beta.14's `ethos lane repair-paradigm --pin`, and the Mise lock records
  beta.14's platform entries.
- `AGENTS.md`: the paradigm's opening paragraph joins the text before the first
  level-two heading.
- The close refresh: `vars.renovate_image` moves to Renovate 45.19.2 by its
  index digest, and uv's and npm's locks are refreshed under the age.
- `CHANGELOG.md`: `## [Unreleased]` records the moves and the releases still
  younger than the age.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes configuration, locks and the agent entry, and its
`.openspec.yaml` sets `skip_specs`.

## Impact

No source, command, workflow shape or release asset changes. Hooks, lanes and
proofs in this repository run ETHOS 0.2.0-beta.14 once the Change lands; a
local proof is not hosted CI, and neither is a publication or installation of
this product. Out of scope: the other supply moves that are still younger than
the age (they wait for the next refresh) and every beta.14 obligation that this
repository does not report.
