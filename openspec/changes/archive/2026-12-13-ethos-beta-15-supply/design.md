# Design

## Context

| Fact            | Value                                                   | Read                                                                 |
| --------------- | ------------------------------------------------------- | -------------------------------------------------------------------- |
| Release         | `v0.2.0-beta.15`, signed tag `d0f16e5c9` at `9eab17bf2` | `gh release view`, 2026-12-13T03:58Z                                 |
| Published       | 2026-12-13T02:51:56Z                                    | same read                                                            |
| Age admits at   | 2026-12-14T03:21:56Z                                    | 24 h from publication plus 30 min                                    |
| Pinned now      | `0.2.0-beta.14`                                         | `.config/mise/config.toml:57`                                        |
| Paradigm report | `conforming`, no obligation                             | `ethos lane repair-paradigm --pin --json` in the lane, under beta.14 |

## Goals / Non-Goals

**Goals:** Move the ETHOS pin to 0.2.0-beta.15 with the product's own writer,
keep every tracked carrier true under it, and leave both Forges on the accepted
head with a passing proof of it.

**Non-Goals:** No change to the declared release age, no exemption mechanism,
no change to the console's product version, and no change to the shared lane
driver in the workstation-notes repository.

## Decisions

**D1 — The age is waived once, at the owner's word, and the waiver is
recorded.** The owner said 「今天升吧」 on 2026-12-13 after being told the
release age would admit the move on 2026-12-14. This Change therefore pins a
release younger than 24 hours, which the age rule otherwise forbids. The waiver
covers this pin only: it edits no age, adds no hold, and creates no exemption
for the next release. The evidence is the ledger's entry of 2026-12-13 and
`proposal.md`'s Why. If a later reader asks why the pin broke its own age rule,
the answer is in those two places, not in an inference from git history.

**D2 — The pin has one writer.** `ethos lane repair-paradigm --pin`, run from
beta.15, writes `.config/mise/config.toml`; `mise lock github:HengYangDS/ethos`
locks it. Hand-editing the pin would put a second writer beside `mise run fix`,
which fills the age and the policy files from that same line. Done when the pin
line changed alone, the lock changed only in ETHOS's entries, each checksum
equals the GitHub asset's digest, and `ethos status` in the lane reports
0.2.0-beta.15.

**D3 — The operations document, and the check that would have caught it.** The
release step documents `ethos land --release ... --tag v<VERSION>` at
`docs/operations/forge-operations.md:113-114`; beta.15 refuses `--tag` as an
unknown argument. The document now states the command without the option and
says the name derives from `VERSION` — which the release step's own guard
already checks before it calls the product. The operations reader in
`tools/release/metadata.py` asserts only the token `ethos land --release`, so
the stale form would have survived this change silently; it now also refuses a
`--tag` token in that document, with the existing contradicted-carrier test
extended to prove the refusal.

**D4 — Two of the three removals have no reader here.** `git grep` over the
tracked tree finds no reader of `governance_context.agent_guidance.sources[].
sections`, `unindexed_plans` or `plan-discoverability`; the only mentions of
`agent_guidance` are prose in `AGENTS.md` naming the field's path, which stays
true. Nothing changes for them. The next proof is the check: if a gate reads
one of those fields, it fails there and this record is corrected.

**D5 — The shared lane driver is out of scope.** `lane-land.zsh:29` in the
workstation-notes repository passes `--tag`, and its owner was told on
2026-12-13. It is not this repository's file, and this repository's release
step is unaffected until it is fixed: the record says so rather than leaving
the next release to discover it.

> Correction (2026-12-13, Change `correct-ethos-beta-15-record`). The paragraph
> above is superseded, and is kept because it records why the fix went to
> another repository. That driver was repaired the same day at `77df790`
> (2026-12-13 12:51:53 +0800, "the release step lets the committed VERSION name
> the tag"): its release step now builds `land --release --expect-head …
> --release-head … --root … --json`, with no tag, and
> `ReleaseStep.test_the_release_step_passes_no_tag` in
> `ethos-lane/test_helper_set.py` asserts that `--tag` appears nowhere in that
> call. Read in that repository on 2026-12-13, the step passes no tag and the
> test passes, so `lane.zsh release` will not fail there.

**D6 — The review's two findings, answered in code.** One independent reviewer
read `a36cb8dc..a3848302` and found two Minor findings, both in the guard D3
added. First, the contradicted-carrier case put `--tag` on the command's first
line, so it never reached the continuation-line branch the refusal claims; a
second case now puts the option on the continued line, and a mutation that makes
the guard read only the first line turns that case red while the first-line case
stays green. Second, `"--tag" in part` also matched `--tag-anchor`, which the
document uses legitimately at `docs/operations/forge-operations.md:321` inside
the parity audit; the match is now a whole option
(`(?<![\w-])--tag(?![\w-])`), with a four-row unit test over first-line,
continuation, `--tag-anchor` and no-option forms. Two claims the reviewer could
not settle were closed here: the lock's five checksums equal the release's own
asset digests (`gh release view v0.2.0-beta.15 --json assets`), and the
CHANGELOG's held releases match `docs/evidence/supply-reading.json` — uv
0.13.15, mise 2026.12.7 and Renovate 45.31.0. The document's other `--tag` uses
at lines 183, 210 and 237 belong to `tools.release.publication verify`, `bundle`
and `both`, not to `ethos land --release`, so the scoped refusal stays silent on
them.

## Risks / Trade-offs

- **A release younger than the age may regress in a way 24 hours would have
  caught.** Mitigation: the full proof and the local check run on this head
  before it lands, and beta.15's own release notes record the three removals.
  This is the trade the owner chose, and it is recorded rather than hidden.
- **The lock's new entries are only as good as the asset digests mise reads.**
  They come from GitHub's API for the release assets and the release's
  attestations; the lane's own bootstrap installs from that lock, which is the
  proof that the entries resolve.
- **The `--tag` refusal in the metadata check could refuse a correct future
  sentence** that mentions `--tag` in another context. The check scopes its
  refusal to the operations document, where every `ethos land --release` action
  is a release, so a false refusal would be fixed by rewording the sentence,
  not by weakening the check.
