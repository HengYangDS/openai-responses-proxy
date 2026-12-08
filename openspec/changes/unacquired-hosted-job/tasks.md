# Tasks

## 1. Guidance

- [ ] 1.1 State in `## Runners` of `docs/operations/forge-operations.md` how
      GitHub reports an unacquired hosted job and that the response is a rerun
      of the run's failed jobs, never a bypass of Admission (D1, D2). Done when
      the section names the annotation, the observed interval, and the rerun.
- [ ] 1.2 Record the guidance in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry names it.

## 2. Verification

- [ ] 2.1 Run `mise run quick`, the governance session and
      `openspec validate --all --strict`. Done when each exits zero on the
      lane's last head that changes more than `tasks.md`; the full proof of
      the archived head covers the ticks after it.
- [ ] 2.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer.
- [ ] 2.3 Re-read the supply immediately before the archive, and apply any
      move it admits first, with its lock and Changelog line, rerunning 2.1.
      Done when the reading reports no admissible move.
