## Context

`tools/release/metadata.py` validates `CHANGELOG.md` before release preparation and admission. Today it checks:

- the `# Changelog` title;
- a preamble that contains the Keep a Changelog 1.1.0 URL and `https://semver.org/`;
- one undated leading `Unreleased` section;
- dated release headings in descending SemVer order;
- canonical change types, each at most once in a section;
- at least one entry in each release.

It does not check the order of change types, and it accepts a change type heading without entries.

Facts read on 2026-12-02:

- The 2.0.0 text is `source/en/2.0.0/index.html.md` in the maintainers' repository (`olivierlacan/keep-a-changelog`,
  commit `08d0df5a`). It describes itself as published on 2026-06-07 and says "It breaks the guidance, not the format".
- The maintainers' `config.rb` keeps 2.0.0 built but unpublished: 1.1.0 remains the site's latest version until they
  release it. The repository has no `v2.0.0` tag, and its latest GitHub Release is v1.1.1.
- The owner's direction of 2026-12-02 is to adopt 2.0.0 as early as possible.
- Of the 125 sections in `CHANGELOG.md`, 12 list their change types in another order than 2.0.0's urgency order. No
  section has an empty change type.
- Releases since 6.0.0 already mark breaking entries with `**Breaking:**`.

## Goals / Non-Goals

**Goals:**

- Declare 2.0.0, with each convention's version pinned in the preamble.
- Check the two format rules of 2.0.0 that a program can decide: urgency order and no empty change type.
- Leave published history as it is.
- Write down the parts of the guidance that need a person's judgment.

**Non-Goals:**

- Rewrite past sections.
- Add comparison links, area names or contributor credits. 2.0.0 leaves them optional, and this repository publishes
  to two Forges, neither of which is the other's authority, so a comparison link would name one host.
- Decide ETHOS's pin or derive the preamble line from it. That belongs to ETHOS.

## Decisions

### D1. Pin both conventions in the preamble

The preamble names `https://keepachangelog.com/en/2.0.0/` and `https://semver.org/spec/v2.0.0.html`, as the 2.0.0
example does. The check requires both URLs exactly. Before, `https://semver.org/` named no version.

### D2. Urgency order from the first release after 8.0.1

2.0.0 lists the change types as Security, Removed, Changed, Deprecated, Fixed, Added. It also says to apply new
conventions from the next release on and to leave past entries as they are. 12 published sections use another order,
so the check cannot apply to all of history.

`CHANGELOG_URGENCY_ORDER_AFTER = "8.0.1"` in `tools/release/metadata.py` declares the boundary. The `Unreleased`
section and every release after 8.0.1 must follow the order. A section may omit any type.

Alternative considered: derive the boundary from the summary line that notes the switch. Rejected, because prose is
not a stable key. This is the same pattern as `RELEASE_PLATFORMS_SINCE`.

### D3. An empty change type is refused everywhere

2.0.0 says to omit a change type with no entries. No published section has one, so the check applies to every section.
A release with no entries at all keeps its existing diagnostic.

### D4. Judgment stays with people; the brief is written down

2.0.0 adds guidance that no check can decide:

- when a change is breaking;
- which type fits;
- leading a security entry with its CVE identifier;
- describing a dependency update by its effect, or leaving it out;
- curating instead of copying commits.

It asks for this brief to be recorded where contributors and agents read it. `AGENTS.md` sends both to
`CONTRIBUTING.md`, so the brief goes in its Release section.

2.0.0 also says to state which interfaces the version number covers. Releases 6.0.0 to 8.0.0 were major because of
these interfaces:

- how clients address and reach the listener;
- installation, upgrade, rollback and handoff;
- the installed payload's format;
- the supported platforms.

The release policy now names them.

### D5. The switch is noted under `Unreleased`

A short summary line opens the `Unreleased` section and moves with it into the next release, as 2.0.0 suggests. The
check already allows prose before the first change type.

## Risks / Trade-offs

- **The maintainers could publish 2.0.0 with different text.** The format is unchanged, and the checked rules
  (urgency order, no empty change type) are stated in the 2.0.0 text read above. If the published text differs, a later
  Change follows it.
- **ETHOS may later derive the preamble line.** ETHOS checks only the heading grammar, which 2.0.0 keeps. If ETHOS
  pins 2.0.0 and derives the line, this repository takes the derivation and drops its local URL constants.
- **A boundary constant can go stale.** It names a published release, so it never needs to move.
