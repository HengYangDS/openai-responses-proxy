## Context

`tools/release/metadata.py` validates `CHANGELOG.md` before release preparation and admission. It checks:

- the `# Changelog` title;
- a preamble that names Keep a Changelog and Semantic Versioning;
- one undated leading `Unreleased` section;
- dated release headings in descending SemVer order;
- canonical change types, each at most once in a section;
- at least one entry in each release.

Facts read on 2026-12-02:

- **Not released.** The maintainers' repository (`olivierlacan/keep-a-changelog`) has no `v2.0.0` tag, and its latest
  GitHub Release is v1.1.1. Its `config.rb` keeps 2.0.0 "written and built on every run, but … unpublished": 1.1.0
  remains the site's latest version.
- **What the 2.0.0 URL serves.** `https://keepachangelog.com/en/2.0.0/` returns a page last modified on 2026-07-11.
  - It lists the change types in the 1.1.0 order.
  - It covers the `**Breaking:**` marker, stating which interfaces the versioning covers, CVE-first `Security`
    entries, dependency updates, deprecation before removal and the preamble.
  - It allows an optional release summary.
  - The maintainers' own changelog on that page dates 2.0.0 to 2026-06-07, with the words "It breaks the guidance,
    not the format".
- **The newer draft.** `source/en/2.0.0/index.html.md` on the maintainers' main branch (commit `08d0df5a`,
  2026-09-03) adds rules that the served page does not have:
  - change types in order of urgency (Security, Removed, Changed, Deprecated, Fixed, Added);
  - omit a change type with no entries;
  - leave past entries as they are.
- **The owner's direction** of 2026-12-02 is to adopt 2.0.0 as early as possible.
- **The repository's history.** Releases since 6.0.0 already mark breaking entries with `**Breaking:**`. 12 of the 125
  sections list their change types in another order than the draft's urgency order.
- **ETHOS's check.** On 2026-12-02, ETHOS 0.2.0-beta.12's readiness refused prose before the first change type of the
  `Unreleased` section with `release_changelog_content_uncategorized`.

Facts read on 2026-12-03:

- **The owner's later direction**, of 2026-12-02 and given to ETHOS's maintainers: the changelog text names no version
  of Keep a Changelog or of Semantic Versioning, its links name only the sites, and every governed repository writes
  the same sentence.
- **The shared sentence.** ETHOS's maintainers set it on 2026-12-03; it is quoted below. Both links returned HTTP 200.
- **ETHOS's version record.** On ETHOS's `dev` (`1018883ab`), the repository-paradigm requirement "Governed
  repositories keep a version identity" and a comment in `src/ethos/contracts/paradigm/paradigm.toml` name Keep a
  Changelog 1.1.0. No code there reads a changelog preamble. ETHOS's maintainers plan a Change that moves that record
  to 2.0.0; its wording goes to the owner first.

> The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow
> [Semantic Versioning](https://semver.org/).

## Goals / Non-Goals

**Goals:**

- Write the entries by the guidance of the served 2.0.0 page, ahead of ETHOS's record.
- State the conventions in the shared sentence, with no version in the changelog's text.
- Write down the guidance of the served 2.0.0 page that needs a person's judgment.

**Non-Goals:**

- Check rules that appear only in the unreleased draft. Urgency order and the omission of empty change types wait until
  the maintainers publish them.
- Rewrite past sections.
- Change ETHOS's version record or derive the sentence from it. Both belong to ETHOS.

## Decisions

### D1. The preamble carries the shared sentence and no version

The preamble carries the shared sentence. The check requires it, however its lines wrap, and refuses a preamble that
carries a version number or a link below either site's root, quoting what it found. A version written as words around
a convention's name (`Keep a Changelog v2`) is refused too.

2.0.0 asks that the preamble pin the version it follows. This repository departs from that on the owner's direction:
the version a governed repository follows is recorded once, by ETHOS, and a version in the preamble would be a second
record that can disagree with it.

Alternative considered: accept any sentence that names both conventions without a version. Rejected, because the owner
asked for one sentence in every repository, and an exact sentence is what a reader of several repositories compares.

### D2. Follow the page that the 2.0.0 URL serves

2.0.0 is not released, and its text is still moving: the main-branch draft adds rules the served page lacks. This
repository follows the served page and writes down only what that page states.

This adoption is an exception to the latest-stable version policy, made on the owner's direction, and it runs ahead of
ETHOS's record, which names 1.1.0 until ETHOS's Change lands. The format is the same in both versions, so the check
accepts the changelog under either. `CONTRIBUTING.md`'s brief carries the 2.0.0 guidance without naming a version, so
ETHOS's record stays the one place a version is written. When the maintainers release 2.0.0, a later Change compares
the released text with the brief.

### D3. Judgment stays with people; the brief is written down

The served page adds guidance that no check can decide:

- when a change is breaking;
- which type fits;
- leading a security entry with its CVE identifier;
- deprecating before removing;
- describing a dependency update by its effect, or leaving it out;
- curating instead of copying commits, and giving the reason.

It asks for this brief to be recorded where contributors and agents read it. `AGENTS.md` sends both to
`CONTRIBUTING.md`, so the brief goes in its Release section.

The brief's readers are the people who install, run or release the proxy, because the Changelog has always recorded
release tooling as well as the product.

2.0.0 also says to state which interfaces the version number covers. Releases 6.0.0 to 8.0.0 were major because of
these interfaces:

- how clients address and reach the listener;
- the command line and its JSON output, including installation, upgrade, rollback and handoff;
- the installed payload's format;
- the supported platforms.

The release policy now names them. Two earlier removals of status counters were not marked breaking: one in 7.0.2 and
one in 8.0.0. Published entries stay as they are.

### D4. No entry records a format switch

The served page allows an optional summary before a release's change types, and suggests noting the switch to 2.0.0.
This Change records no switch: the preamble names no version, so there is no switch to note, and an entry that named
one would break the rule it states. ETHOS's readiness also refuses prose before the first change type.

### D5. Comparison links stay out

2.0.0 asks for a reference link per version, pointing at a comparison on the host. This repository publishes to two
Forges, neither of which is the other's authority, so a comparison link would name one of them. The Changelog keeps no
version links. This is a deliberate departure from 2.0.0, as it was from 1.1.0.

## Risks / Trade-offs

- **The maintainers could release 2.0.0 with different text.** The draft already differs from the served page. The
  check depends on neither. The brief follows the served page, and a later Change aligns it with the released text.
- **ETHOS's record names 1.1.0 until its Change lands.** Owner: ETHOS's maintainers; next action: their Keep a
  Changelog 2.0.0 Change, whose wording the owner reviews first. Until then, ETHOS's record and this repository's brief
  name different versions of the same format. The check reads no version, so neither outcome needs a change here.
- **ETHOS may derive the sentence later.** This repository then takes the derivation and drops its constant.
