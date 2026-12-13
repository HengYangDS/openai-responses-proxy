# Proposal

## Why

`ethos-beta-15-supply` landed at `e22e9b0a`. Two sentences of its record say
something that stopped being true an hour before they were written: `design.md`
D5 and the proposal's out-of-scope paragraph both state that the shared lane
driver's release step (`lane-land.zsh` in the workstation-notes repository)
still passes `--tag`, so `lane.zsh release` would fail there until it was
repaired.

That driver was repaired at `77df790` on 2026-12-13 12:51:53 +0800 ("the
release step lets the committed VERSION name the tag"), and its own test
`ethos-lane/test_helper_set.ReleaseStep.test_the_release_step_passes_no_tag`
asserts that the call carries `--tag` nowhere. Read at 2026-12-13 16:4x CST in
that repository: the release step passes
`land --release --expect-head … --release-head … --root … --json` and no tag,
and the test passes.

A landed record a later reader cannot rely on is worse than none. The next
release would look for a failure that cannot happen, and the next reader would
have to decide which of two statements about one file is the true one.

## What Changes

- `openspec/changes/archive/2026-12-13-ethos-beta-15-supply/design.md` D5: the
  sentences that say the driver still passes `--tag` are marked superseded by
  `77df790`, with the commit, its date and the test that pins the new form.
  The original sentences stay, so the record still shows what was believed and
  why the fix was routed to its owner.
- The same Change's `proposal.md` out-of-scope paragraph: corrected the same
  way.
- Nothing else: no code, no configuration, no pin, no publication, no gate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

Two documents of one archived Change. Nothing in the product, the toolchain,
the gates or the dependencies moves, and no specification changes: this
corrects a statement about another repository's file.
