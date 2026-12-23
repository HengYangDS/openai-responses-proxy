# Design

## Context

| Fact                 | Value                                                         | Read                                           |
| -------------------- | ------------------------------------------------------------- | ---------------------------------------------- |
| Release              | `v0.2.0`, stable                                              | `gh release view v0.2.0`, 2026-12-23 18:14 CST |
| Published            | 2026-12-23T05:15:52Z                                          | the same reading                               |
| ETHOS's own wait     | `supply.ethos_release_age_seconds`, 0 unless declared         | ETHOS `repository/paradigm/release_age.py`     |
| Home of an exemption | the resolver's own list in the repository's tracked file      | ETHOS `docs/reference/configuration.md`        |
| Oldest Mise accepted | 2026.12.7, which has `minimum_release_age_excludes`           | `settings.toml` of jdx/mise at that tag        |
| Source-checkout form | 10 gates, 7 gaps on this repository; the installed form has 0 | ETHOS `CHANGELOG.md`, 0.2.0                    |

## Goals / Non-Goals

**Goals:** Take ETHOS 0.2.0 now, and state ETHOS's exemption once where the
resolver reads it, so that no later ETHOS move needs a waiver.

**Non-Goals:** No change to the 24-hour age, no exemption of another pin, no
product version change, and no edit to another repository.

## Decisions

**D1 — Mise's own list is the one declaration.** `.config/mise/config.toml`
gains `minimum_release_age_excludes = ["github:HengYangDS/ethos"]` beside
`minimum_release_age`. `tools.quality.supply` reads that list; it holds no name
of its own. Two alternatives were refused: another waiver, because the next
release asks the same question again, and an entry in
`.config/checks/supply/policy.toml`, because that would be a second list beside
the one that Mise and ETHOS read. A repository test compares the list with its
complete accepted set, so adding a name is a reviewed change. That comparison is
also what refuses the other forms Mise accepts, a wildcard or a short name, which
the reading does not expand. The reading records the names it applied, and the
offline check compares them with the list as it compares the age. Done when the
supply reading admits the newest stable ETHOS release at publication and holds
every other pin for the declared age.

**D2 — A pre-release pin is older than its stable release.** `supply.key`
parsed every part of a version as a number and raised on `0.2.0-beta.18`. The
fault was hidden while no stable ETHOS release had passed the age. It now orders
the numbers first and a pre-release below its release. It does not order two
pre-releases of one version, which the reading never compares. Done when a
reading of a pre-release pin names the stable release as its move.

**D3 — The pin has one writer.** 0.2.0's `ethos lane repair-paradigm --pin`
writes the pin line, and `mise lock github:HengYangDS/ethos` locks it. The
runtime is selected only after `ethos-beta-18-reported-gaps` has landed, because
that landing runs beta.18 from the repository's shared selection. Done when the
lock changed only in ETHOS's entries, each checksum equals the GitHub asset's
digest, and `ethos status` in the lane reports 0.2.0.

**D4 — The seven source-checkout gaps are checked, not assumed.** ETHOS's own
run of 2026-12-23 reports them when ETHOS runs from its source tree, and none
when it runs installed. This repository pins the installed form. The full proof
of this Change under the installed 0.2.0 decides. Done when that proof passes,
or when each gap that it names is answered here.

## Risks / Trade-offs

- **An ETHOS release can regress without a day's wait.** The full proof runs
  under it before it lands, and moving the pin back is one Change.
- **The exemption skips the age for every later ETHOS release.** That is the
  owner's decision; the move itself still needs a Change, a proof and a review.
