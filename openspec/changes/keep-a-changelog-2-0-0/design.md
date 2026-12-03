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
- **What the pinned URL serves.** `https://keepachangelog.com/en/2.0.0/` returns a page last modified on 2026-07-11.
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

## Goals / Non-Goals

**Goals:**

- Declare 2.0.0 with both conventions pinned in the preamble.
- Write down the guidance of the served 2.0.0 page that needs a person's judgment.

**Non-Goals:**

- Check rules that appear only in the unreleased draft. Urgency order and the omission of empty change types wait until
  the maintainers publish them.
- Rewrite past sections.
- Decide ETHOS's pin or derive the preamble line from it. That belongs to ETHOS.

## Decisions

### D1. Name both conventions without a version

The preamble carries the sentence that ETHOS 产品构建 stated on 2026-12-03 13:21:

> The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow
> [Semantic Versioning](https://semver.org/).

The check requires that sentence after normalizing its whitespace, and refuses a preamble that names a version of
either convention in words (`Keep a Changelog 2.0.0`) or in a link (`keepachangelog.com/en/`, `semver.org/spec/`).
The version a repository follows is written once, in ETHOS's paradigm pin, on the owner's direction of 2026-12-02
(ETHOS's R-59).

Alternative considered: keep the pinned 2.0.0 and Semantic Versioning 2.0.0 URLs. Rejected on the owner's direction,
and because a preamble that names a version duplicates the pin, which then has two places to disagree.

### D2. Follow the page the pinned URL serves

2.0.0 is not released, and its text is still moving: the main-branch draft adds rules the served page lacks. The
pinned URL is what a reader follows, so this repository follows the served page and checks only what that page states.

This adoption is an exception to the latest-stable version policy, made on the owner's direction. When the maintainers
release 2.0.0, a later Change compares the released text with this one.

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
  check here depends only on the pinned URL. The brief follows the served page, and a later Change aligns it with the
  released text.
- **ETHOS owns the pinned version.** This repository's check reads no version, so a change to ETHOS's pin needs no
  change here. If ETHOS later derives the sentence, this repository takes the derivation and drops the constant.
