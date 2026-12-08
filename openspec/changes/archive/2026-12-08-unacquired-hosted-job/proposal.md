# Proposal

## Why

GitHub cancels a hosted job that no runner acquires. The job ends about 15
minutes after it was created, runs no step, and carries the check-run
annotation "The job was not acquired by Runner of type hosted even after
multiple attempts", with GitHub's notice that macOS arm64 runners face capacity
constraints. The run records show it on 2026-12-03, 2026-12-07 and 2026-12-08 (UTC),
each time on a `macos-latest` job, and each time the cancelled job kept
`Admission` from passing until the run's failed jobs were rerun.
`docs/operations/forge-operations.md` says that missing runner capacity never
permits weakening a gate, but not how to recognize this cancellation or what to
do about it.

## What Changes

- `docs/operations/forge-operations.md`, `## Runners`: state how GitHub reports
  an unacquired hosted job, that such a cancellation is no verdict on the
  change, and that when every other failed job of the attempt is such a job the
  response is to rerun the run's failed jobs and read `Admission` again, never
  to bypass `Admission`; a job that a runner took stays a verdict.
- `CHANGELOG.md`: `## [Unreleased]` records the guidance.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change changes operations documentation, and its `.openspec.yaml`
sets `skip_specs`.

## Impact

No source, command, workflow, gate or release asset changes, apart from any
move that the close supply refresh admits (task 2.3). The guidance
describes hosted CI on GitHub; it does not change local proof, GitLab's guest
runners, publication or installation. Out of scope: changing the macOS runner
label or adding runners, and the local helpers that automate the rerun, which
are not part of this repository.
