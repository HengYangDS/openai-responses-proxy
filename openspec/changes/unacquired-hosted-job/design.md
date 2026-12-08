# Design

## Context

Readings of GitHub's check runs for this repository, taken on 2026-12-08
and 2026-12-09; dates and times are UTC. Each is a `macos-latest` job with no runner and no step:

- pull request run 47091847674, attempt 1 (2026-12-03): two jobs cancelled
  15 minutes after creation;
- dev push run 47852609233, attempt 1 (2026-12-07): one job, the one whose
  cancellation blocked main;
- dev push run 48072725901, attempts 7 to 9 (2026-12-08): two jobs each time;
- dev push run 48133028002, attempt 1 (2026-12-08): one job, created
  18:48:41Z and cancelled 19:03:43Z.

The annotations of the 2026-12-07 and 2026-12-08 jobs read
"[failure] The job was not acquired by Runner of type hosted even after
multiple attempts" and "[notice] Due to capacity constraints, jobs targeting
macOS arm64 runners may experience longer queue times."; the 2026-12-03 run's
annotations could not be read (GitHub answered with an error), so it rests on
its job records. In every case Admission did not pass on that attempt, and the
run's last attempt, after a rerun of its failed jobs, succeeded.

## Goals / Non-Goals

**Goals:** a maintainer who meets the cancellation recognizes it from the
annotation and reruns, instead of reading it as a product failure or looking
for a way around Admission.

**Non-Goals:** no change to the workflows, the runner labels, the timeouts or
Admission, and no automatic rerun in CI.

## Decisions

### D1. Put the guidance in `## Runners`

That section already owns the rule that runner capacity never weakens a gate.
The cancellation is a capacity fact, so its recognition and its response belong
beside that rule rather than in the landing order or in CONTRIBUTING.

### D2. Name the annotation, not the runs

The annotation text is what a maintainer sees on the job; the dates and run
numbers stay here as the reading behind the guidance. "About 15 minutes" is the
observed interval, not a documented GitHub limit, and the text says so.

## Risks / Trade-offs

- [GitHub changes the annotation or the interval] → the guidance names the
  observed text and interval as observations, so a change is visible as a
  mismatch rather than read as a rule.
- [a rerun hides a real failure] → only a job with no runner and no step is
  rerun; a job that ran and failed is a verdict.
