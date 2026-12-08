# Proposal

## Why

The 8.0.5 release exposed a gap the policy leaves open: the order between
publishing a release and archiving its Change is nowhere stated. The second
half of 8.0.5 had to work it out from the tooling — publish, tick from the
evidence, archive, prove the archived head, land — and the first half of the
attempt misfired because of it: the first `lane archive-change` call created
the archive commit and blocked on proof, and the second, run after the proof
passed, reported `openspec change incomplete` because the Change had already
moved to the archive. A reader cannot tell from the policy that the order is
publish-then-archive, nor that the archive head needs its own proof. 8.0.4
reached the same order by hand (its publish tasks were ticked in `374f6fb9`,
after its tag and Releases) but left it no more written than 8.0.5 did.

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
