# Design

## Context

`docs/governance/release-and-change-policy.md` states that a delivery-inclusive
Change stays active while publication consumes it and that archive follows, but
not the order of the steps in between. `lane archive-change` refuses while an
OpenSpec task is unticked. The 8.0.5 release resolved the tension by publishing
first and ticking from evidence; 8.0.4 had resolved it by writing the results
into the checklist before the runs existed. Only the first is compatible with
the truthful-completion rule, and nothing in the policy says so.

## Goals / Non-Goals

**Goals:** a release Change's order after review is stated once, where the
release rules already live, and the tick rule that follows from it is explicit.

**Non-Goals:** changing the tag, bundle or Release commands, the OpenSpec
lifecycle, or the archive tool; adding a specification delta.

## Decisions

### D1. The policy owns the order, not the specification

`release-governance` states what a publication must satisfy (signed annotated
tag, exact bundle, dual-Forge parity). The order in which a Change records those
acts is process, and the policy's `Change admission` and `Closeout` sections are
where process lives. `skip_specs` is therefore correct.

### D2. One section names the five steps and the tick rule beside them

A reader decides from one place. The order is written as the sequence the
repository has actually used twice, with the one condition the file already
carries held beside it: a peer's absence makes a publication one-sided rather
than blocking, so the Releases step names the declared topology instead of
demanding both Forges.

### D3. The second proof of the release head stays

Publishing before the archive means the archive head differs from the tagged
head only by the ticked checklist, and it needs its own proof. That proof is
cheap and it is what makes the archive head's admission true; the design keeps
it rather than weakening the archive gate.

## Risks / Trade-offs

- [a release pays two full proofs] → about five minutes of host time, measured
  on 8.0.5 (release head 3m49s, archive head 4m51s); the alternative is a
  checklist that states results before they exist.
- [the order lives in prose a Change can still miss] → the landing helper and
  the Change template are the places to enforce it later if it recurs.
