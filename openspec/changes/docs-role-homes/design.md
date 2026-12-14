# Design

## Context

The documentation tree holds 17 Markdown pages and one machine-readable file, 18
files in all.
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

### D5. Every home carries an index

The archive proof's gate refused the first archive head with
`docs_readme_missing:docs/governance/README.md`: a role home needs a `README.md`.
The governance home gains an index that lists its two policies, both policies
name it as their `part_of`, and `docs/README.md` links it, as it links the other
homes' indexes. That archive head was compensated and the gap fixed before the
Change was archived again.

### D4. Repair every reference in one commit, and let the existing checks prove it

The references are: `docs/README.md` (two table rows, plus the Governance row
naming the evidence policy), `AGENTS.md` lines 26–27, `CONTRIBUTING.md` at three
places, `docs/decisions/dr-0004-…` at one, `tools/release/metadata.py`'s path
list and its operations reader,
`tests/quality/repository/test_publication.py`'s path strings, and one link
target in the `CHANGELOG.md` 1.0.25 entry. A link target is navigation, not the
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

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered `approve-with-minor`: three Minor findings and three Nit findings,
each taken.

1. The changelog entry said "four documentation pages" while five left their old
   homes. It says five.
2. The Context paragraph counted 18 Markdown pages; the tree holds 17 pages and
   the machine-readable reading, 18 files in all. It says so.
3. The edited historical link target was named a `7.x` entry; it is in the
   `## [1.0.25] - 2026-07-23` section. D4 names that entry.
4. "Five renames" overstated what Git shows: `afb361f1` records four renames and
   the research index rewritten (16% similar to its old page). Task 1.1 says
   that.
5. Task 1.3 said the grep found only this Change's record; it also finds
   `CHANGELOG.md`'s own line announcing the removal, which describes the removal
   and is not a stale reference. The task names it.
6. The research index restated the supply reading's path, which the evidence
   policy and the release policy already own. It now points at the evidence
   policy's statement instead of repeating it.
