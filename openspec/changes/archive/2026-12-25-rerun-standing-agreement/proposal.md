# Proposal

## Why

`docs/guides/forge-operations.md` requires the owner's agreement before
rerunning an attempt whose failed or cancelled jobs were all hosted jobs that
no runner acquired, and the same agreement for every later rerun. Between
2026-12-22 and 2026-12-25 the hosted macOS arm64 runner shortage made that
class of failure recur in this repository: PR 318, PR 319-321, PR 322-325 and
the `dev` pushes each met it. Every rerun stopped and waited for the owner's
word. On 2026-12-24 the owner gave a standing instruction, auto-rerun until
merged and published; on 2026-12-25 the owner said 「按照你认为的最佳方式推进」,
read as accepting the recommendation to write that standing agreement into the
guide.

## What Changes

- `docs/guides/forge-operations.md` (`## Runners`): a run whose every failed or
  cancelled job is an unacquired hosted job is rerun under the owner's standing
  agreement of 2026-12-24, given for a landing and its publications until they
  are done, without asking again for each rerun: the run and each rerun are
  reported to the owner, with at least 30 minutes between reruns, and any job a
  runner took ends the reruns as a verdict.
- `openspec/specs/release-governance/spec.md`: the `A hosted job was never
acquired` scenario states the same rule.
- `CHANGELOG.md` records the change under `## [Unreleased]`.

No product code changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: the `A hosted job was never acquired` scenario reruns
  a run whose failed or cancelled jobs are all unacquired hosted jobs under the
  owner's standing agreement, reported to the owner and at least 30 minutes
  apart, with a job a runner took still a verdict.

## Impact

- Documentation only: `docs/guides/forge-operations.md`,
  `openspec/specs/release-governance/spec.md` (through the spec delta) and
  `CHANGELOG.md`.
- Out of scope: the workflows, runner labels, timeouts and `Admission`; the
  verdict rule for a job a runner took (including a failure on an external
  network error); and the session helper scripts in the ignored `build/` tree.
