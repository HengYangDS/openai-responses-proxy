# Design

## Context

Readings of GitHub's check runs for this repository, taken on 2026-12-08
and 2026-12-09; dates and times are UTC. Each is a `macos-latest` job with no runner and no step:

- pull request run 47091847674, attempt 1 (2026-12-03): two jobs cancelled
  15 minutes after creation;
- dev push run 47852609233, attempt 1 (2026-12-07): one job;
- dev push run 48072725901, attempts 7 to 9 (2026-12-08): two jobs each time;
- dev push run 48133028002, attempt 1 (2026-12-08): one job, created
  18:48:41Z and cancelled 19:03:43Z.

Every one of these jobs carries the annotations "[failure] The job was not
acquired by Runner of type hosted even after multiple attempts" and "[notice]
Due to capacity constraints, jobs targeting macOS arm64 runners may experience
longer queue times." In every case `Branch proof`, which runs always and needs
every verification job, failed, so `Admission` did not pass on that attempt;
the run's last attempt, after `gh run rerun --failed`, succeeded, and in it the
cancelled jobs ran again while the jobs that had passed kept their runs.

Jobs cancelled by a person also show no runner and no step (run 48072725901,
attempts 2 to 4), with the annotation "The run was canceled by @…". The
annotation, not the empty step list, tells the two apart.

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
observed interval (15 minutes 2 to 3 seconds after creation), not a documented
GitHub limit, and the text says so. It is not the job's own `timeout-minutes`
either: jobs whose limit is 20 or 30 minutes in `.github/workflows/verify.yml`
(native assets and release compatibility) were cancelled at the same interval,
and that limit counts only time a job spends running, which these jobs never
did.

### D3. Rerun only an attempt whose failures are all unacquired jobs

`gh run rerun --failed` reruns every failed or cancelled job of the attempt and
their dependents, so a real failure in the same attempt would be rerun too and
could pass by chance. The guidance therefore reruns only when every failed or
cancelled job, apart from `Branch proof` and `Admission` failing because of
them, is an unacquired one, and it keeps a job that a runner took, failed or
timed out, as a verdict.

## Risks / Trade-offs

- [GitHub changes the annotation or the interval] → the guidance names the
  observed text and interval as observations, so a change is visible as a
  mismatch rather than read as a rule.
- [a rerun hides a real failure] → D3 reruns only an attempt whose failures
  are all unacquired jobs, recognized by the annotation, which a job a runner
  took or a person cancelled does not carry.
- [capacity stays short] → a rerun can meet the limit again; on 2026-12-08 run
  48072725901 met it on three attempts in a row before the fourth passed.
