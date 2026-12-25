# Design

## Context

Facts read on 2026-12-25 in the lane at `66893702`:

| Fact                         | Value                                                                                                                                             | Read                                                                     |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Current guide rule           | report the run to the owner; rerun only after the owner's agreement; each later rerun needs the same                                              | `docs/guides/forge-operations.md` Runners                                |
| Current spec scenario        | `A hosted job was never acquired`: reported to the owner and rerun only after the owner's agreement                                               | `openspec/specs/release-governance/spec.md`                              |
| Rule origin                  | `supply-ci-engineering` D5, 2026-12-20, after the 2026-12-17 retrospective recorded five cancellations                                            | `openspec/changes/archive/2026-12-20-supply-ci-engineering/design.md`    |
| Owner instruction 2026-12-23 | at most 3 reruns per run, 30 minutes apart, for the compat and 0.2.0 landings and their publications                                              | progress record                                                          |
| Owner instruction 2026-12-24 | 「现在起自动重跑，直到合并发布完成」: read as no deadline and no count; only runs that lacked a runner, 30 minutes apart; any other failure stops | progress record                                                          |
| Owner instruction 2026-12-25 | 「你的建议是什么」「按照你认为的最佳方式推进」: read as accepting the recommendation to write the standing agreement into the guide               | this session                                                             |
| Session helper               | `after-run.sh` sleeps 1800 s between reruns and treats only an unacquired-only failure as rerunnable; any other failure exits                     | ignored `build/runtime/work/issuer-boundary-design/scripts/after-run.sh` |

## Goals / Non-Goals

**Goals:** an unacquired-only failure is rerun under a standing agreement,
without asking the owner for each rerun, at least 30 minutes apart, reported to
the owner; the spec and the guide carry the same rule.

**Non-Goals:** no change to the workflows, runner labels, timeouts or
`Admission`; a job a runner took remains a verdict, including a failure on an
external network error; the session helper scripts in the ignored `build/`
tree are not part of the tracked change.

## Decisions

**D1 — The standing agreement replaces the per-rerun agreement in both
documents.** The spec scenario's last bullet and the guide's `## Runners`
paragraph change together. The condition that selects the run stays as it is:
every failed or cancelled job of the attempt is an unacquired hosted job,
recognised by the period annotation. Under the owner's standing agreement of
2026-12-24, given for a landing and its publications until they are done, the
guide reports the run and each rerun to the owner and reruns the unacquired
jobs with `gh run rerun <run> --failed` without asking again for each rerun,
with at least 30 minutes between reruns; a job a runner took ends the reruns
as a verdict. The spec states the agreement without its date; the guide names
it and its scope.

**D2 — No count or deadline in the standing agreement.** The owner's
instruction of 2026-12-24 named no count and no deadline; an earlier explicit
count of three had run out while the shortage continued. The reported reruns
and the owner's ability to withdraw the agreement are the stop; the agreement
ends when the landing and its publications are done.

**D3 — A job a runner took stays a verdict.** The existing sentence stays: a
job a runner took, with steps, is a verdict whether it failed or was cancelled
by its own `timeout-minutes`, and so is a run that a person cancelled; a
verdict ends the reruns and none of these is a reason to bypass `Admission`.
A failure on an external network error, such as run 51660602713 attempt 2's
`gh release download` timing out on the GitHub API, remains a verdict; this
Change does not rerun it under the standing agreement and does not broaden the
guide beyond its verdict sentence.

**D4 — Where the record lives.** The guide states the rule and its date; the
owner's words and the shortage it answers stay in this design and in the
progress record. The `CHANGELOG.md` entry sits under `## [Unreleased]` in
`### Changed`.

**D5 — The close supply refresh runs in this Change.** Before archive the lane
runs `mise exec --locked -- uv lock --upgrade` and `mise exec --locked -- npm
update --package-lock-only`, reads what moved from each lock's own diff, and
rewrites the reading with `mise run supply:write`, as the release policy's close
refresh requires. At 2026-12-25T04:43:05Z the refresh moved `python-discovery`
1.9.15 -> 1.9.16 in `uv.lock` and `tar` 8.1.12 -> 8.2.0 in `package-lock.json`
(the age had admitted both); the rewritten reading records 0 moves due, 8 held,
46 rows. `tar` 8.2.0 stays within `skills` 1.12.2's `^8.1.5`; the `npm audit`
total stays 0.

## Risks / Trade-offs

- [an unbounded rerun loop while the shortage lasts] → each rerun is reported to
  the owner, who can withdraw the agreement; a job a runner took ends the
  reruns; the condition still requires every failed or cancelled job to be
  unacquired.
- [a reader takes the standing agreement as a general permission] → the guide
  keeps the unacquired-only condition and the verdict sentence beside it.
- [a rerun hides a real failure] → D3: an attempt with any job a runner took is
  a verdict and is never rerun under the agreement.
