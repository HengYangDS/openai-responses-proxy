# Design

## Context

The documentation tree holds 18 Markdown pages and one machine-readable file.
Each page's front matter declares `subject`, `role` and `state`; the role is what
decides its home.

| Page                                                                       | role                  | Now           | Home          |
| -------------------------------------------------------------------------- | --------------------- | ------------- | ------------- |
| README.md                                                                  | index                 | docs/         | docs/         |
| architecture/README.md, authority-and-runtime-boundary.md, threat-model.md | index, explanation ×2 | architecture/ | architecture/ |
| decisions/README.md and six DR-000N pages                                  | index, decision ×6    | decisions/    | decisions/    |
| governance/release-and-change-policy.md                                    | policy                | governance/   | governance/   |
| evidence/evidence-policy.md                                                | policy                | evidence/     | governance/   |
| operations/forge-operations.md                                             | how-to                | operations/   | guides/       |
| evidence/README.md                                                         | index                 | evidence/     | research/     |
| evidence/listen-queue-measurement.md                                       | evidence              | evidence/     | research/     |
| evidence/windows-real-machine-validation.md                                | evidence              | evidence/     | research/     |
| evidence/supply-reading.json                                               | — (machine read)      | evidence/     | evidence/     |

The role-to-home table is ETHOS's DR-0044 (updating DR-0042): policy →
governance; explanation → architecture; reference → reference; how-to, tutorial →
guides; decision → decisions; research, findings, evidence → research; plan,
progress → plans. An index, template or history page lives with the pages it
indexes, shapes or records. A reading that a tool or a requirement names by its
path keeps that path.

## Goals / Non-Goals

**Goals:** every page sits in its role's home, every reference resolves, and the
two readers that name the operations page read the new one.

**Non-Goals:** moving `supply-reading.json` (its two named readers would need a
spec delta and a tool change); adding a role-home check of our own (ETHOS's
post-0.2.0 gate owns that); replaying `CHANGELOG` history's wording, archived
Changes or `openspec/changes/archive/`, whose old paths record what was true
then.

## Decisions

### D1. Move by declared role, not by directory name

Each page moves to the home its own front matter's `role`, by the table. A page
whose role fits no home stays where it is and is reported to ETHOS's owner;
none does here.

### D2. Keep `docs/evidence/supply-reading.json`

`release-governance` line 711 names it, and `tools/quality/supply.py`'s
`READING` constant reads it; `supply:write`, the offline check and both Forges'
CI read that pair. Moving the file means moving the requirement and the reader in
the same Change, which this Change does not attempt. `docs/evidence/` therefore
remains as the directory that holds one reading.

### D3. The index follows its pages

`docs/evidence/README.md` becomes `docs/research/README.md`, and its text is
rewritten to index the research home: the two observations, with the evidence
policy's new path named and linked. The `part_of` relation of each moved page is
rewritten so it still resolves: `../README.md` for a page that moves into a home
whose index is `docs/README.md`, `README.md` for a page that moves beside its own
index.

### D4. Repair every reference in one commit, and let the existing checks prove it

The references are: `docs/README.md` (two table rows, plus the Governance row
naming the evidence policy), `AGENTS.md` lines 26–27, `CONTRIBUTING.md` at three
places, `docs/decisions/dr-0004-…` at one, `tools/release/metadata.py`'s path
list and its operations reader,
`tests/quality/repository/test_publication.py`'s path strings, and one link
target in a `CHANGELOG.md` 7.x entry. A link target is navigation, not the
historical record: the entry's text stands and only its destination changes.
Archived Changes are not edited at all, because their paths are the record of
what the repository held then. The repository's publication tests already read
the operations page, so a missed repair fails them; a repository-wide `git grep`
for the old paths (excluding `openspec/changes/archive/`) is the second reading.

## Risks / Trade-offs

- [a reader outside the repository keeps the old path] → the move is one change
  in one commit, and `docs/README.md` is the entry everyone is pointed to.
- [a reference is missed] → `test_publication.py` reads the operations page and
  fails without it; the `git grep` in task 1.3 covers the rest.
- [ETHOS's table changes before its gate ships] → each page here follows a role
  it already declares, so a changed table would move a page again only if the
  role's home itself changed.
