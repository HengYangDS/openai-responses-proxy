# Proposal

## Why

Every page under `docs/` declares its role in its front matter, but four of them
sit in directories that are not the role's home. The owner's decision of
2026-12-10 gives every ETHOS-governed repository the same seven first-level role
homes — governance, architecture, reference, guides, decisions, research, plans
— and ETHOS records the role-to-home table as DR-0044, which updates DR-0042.

Measured in this lane:

- `docs/evidence/evidence-policy.md` declares `role: policy` and belongs under
  `governance/`.
- `docs/operations/forge-operations.md` declares `role: how-to` and belongs
  under `guides/`; `operations/` is not a role home at all.
- `docs/evidence/listen-queue-measurement.md` and
  `docs/evidence/windows-real-machine-validation.md` declare `role: evidence`
  and belong under `research/`, with the index that lists them.
- `docs/evidence/supply-reading.json` is not a page: it is a machine reading
  that `release-governance` names at line 711 and `tools/quality/supply.py`
  reads at its `READING` constant. The rule keeps such a file at its path.

The other pages already sit in their homes: two explanations under
`architecture/`, six decisions under `decisions/`, and one policy under
`governance/`.

## What Changes

- `docs/evidence/evidence-policy.md` → `docs/governance/evidence-policy.md`.
- `docs/operations/forge-operations.md` → `docs/guides/forge-operations.md`, and
  `docs/operations/` is removed.
- `docs/evidence/listen-queue-measurement.md`,
  `docs/evidence/windows-real-machine-validation.md` and
  `docs/evidence/README.md` → `docs/research/`; the index becomes the research
  home's index.
- `docs/evidence/supply-reading.json` stays where it is.
- Every reference to a moved page is repaired in the same commit:
  `docs/README.md`'s table, `AGENTS.md`, `CONTRIBUTING.md`,
  `docs/decisions/dr-0004-…`, `tools/release/metadata.py` (its path list and the
  reader that loads the operations page) and
  `tests/quality/repository/test_publication.py`.
- `CHANGELOG.md`'s `## [Unreleased]` records the move.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. `supply-reading.json` keeps its path, so
`release-governance` is untouched, and the Change sets `skip_specs`.

## Impact

Documentation paths change, so links and the two readers that name them change
with them; no product code, payload, CI job or release asset changes. Readers of
the old paths outside this repository (a bookmark, a note) need the new path; the
repository's own governance checks would fail on an unrepaird reference.
