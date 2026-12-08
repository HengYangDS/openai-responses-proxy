# Proposal

## Why

The 8.0.5 release exposed a gap the policy leaves open: a release Change's
publication tasks can only be true after its tag and Releases exist, while
`lane archive-change` refuses while any task is unticked. The 8.0.4 record
resolved it by ticking its publish tasks before the tag existed, with the tag
object and run numbers written into the checklist ahead of their evidence. The
repository's truthful-completion rule forbids that, and 8.0.5 paid a second
full proof to avoid it. Neither the order nor the tick rule is written down.

## What Changes

- `docs/governance/release-and-change-policy.md` states the order a release
  Change follows after its review: land the release record, create and publish
  the signed tag, create both Releases from the one verified bundle and read
  them back, tick the publication tasks from that evidence, then archive and
  prove the archive head.
- It states the tick rule that follows: a publication task ticked before its
  tag or Release exists is a claim ahead of its evidence.
- No code, command, workflow or packaged file changes, and no specification
  delta: the rule belongs to the policy that already governs archive order.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the `release-governance` specification states what a publication and a
tag must satisfy, not the order in which a Change records them. The policy is
that order's owner.

## Impact

One governance document gains one section-level rule and five explicit steps.
No code, command, workflow, packaged file or installed artifact changes, and no
specification gains or loses a requirement.
