# Design

## Context

| Fact            | Value                                                   | Read                                                                   |
| --------------- | ------------------------------------------------------- | ---------------------------------------------------------------------- |
| Release         | `v0.2.0-beta.18`, tag at `75c0a7de`                     | local `git show v0.2.0-beta.18`, 2026-12-22 19:02 CST                  |
| Published       | _pending_                                               | `gh release view v0.2.0-beta.18`                                       |
| Age admits at   | _pending_                                               | 24 h from publication plus 30 min                                      |
| Pinned now      | `0.2.0-beta.15`                                         | `.config/mise/config.toml:55`                                          |
| Paradigm report | `pass`, no gap                                          | `ethos status --json`, 2026-12-22, at `6921b7ee` under beta.15         |

## Goals / Non-Goals

**Goals:** Move the ETHOS pin to 0.2.0-beta.18 with the product's own writer,
declare the screen module the profile now names, keep every tracked carrier
true under beta.18, and leave both accepted refs on the accepted head with a
passing proof of it.

**Non-Goals:** No change to the declared release age, no exemption mechanism,
no change to the product version, and no change to any source module that
writes the screen.

## Decisions

**D1 — The age is waived once, at the owner's word, and the waiver is
recorded.** The owner chose 「今天升（豁免一次）」 on 2026-12-22 after being told
the release age would admit the move one day after publication. This Change
therefore pins a release younger than 24 hours, which the age rule otherwise
forbids. The waiver covers this pin only: it edits no age, adds no hold, and
creates no exemption for the next release. The evidence is the ledger's entry
of 2026-12-22 and `proposal.md`'s Why.

**D2 — The pin has one writer.** beta.18's `ethos lane repair-paradigm --pin`,
run from an installed beta.18 runtime, writes `.config/mise/config.toml`;
`mise lock github:HengYangDS/ethos` locks it. Done when the pin line changed
alone, the lock changed only in ETHOS's entries, each checksum equals the GitHub
asset's digest, and `ethos status` in the lane reports 0.2.0-beta.18.

**D3 — The profile names the module that writes the screen.** `.ethos/profile.toml`
gains `[screen] modules = ["src/openai_responses_proxy/cli/presentation.py"]`.
The `screen-surface` Change routed every screen write through that module, so
it is the one tracked module that owns the product's standard output and
standard error. Done when `ethos status --json` under beta.18 reports no
`repository_paradigm_screen_output` or `repository_paradigm_structured_logging`
gap and no unused-entry gap in `.ethos/profile.toml`.

**D4 — No other beta.18 obligation reaches this repository.** beta.18's
changelog has Added, Changed and Fixed sections and no removal. Its `[screen]`
reporting gaps block nothing; the design owner anchor belongs to ETHOS's own
repository; the gate input key change states that no verdict changes and that a
first comparison reads `none`. The tree's next `ethos status` and proof are the
check: if another obligation appears, this record is corrected.

## Risks / Trade-offs

- **A release younger than the age may regress in a way 24 hours would have
  caught.** Mitigation: the full proof and the local check run on this head
  before it lands, and beta.18's own release notes record every change. This is
  the trade the owner chose, and it is recorded rather than hidden.
- **The lock's new entries are only as good as the asset digests mise reads.**
  They come from GitHub's API for the release assets; the lane's own bootstrap
  installs from that lock, which is the proof that the entries resolve.
- **The declared screen module list may miss a writer the detector reports.**
  The paradigm report under beta.18 names any writer outside the declared set;
  the repair is to add that tracked path to `[screen].modules` and rerun.
