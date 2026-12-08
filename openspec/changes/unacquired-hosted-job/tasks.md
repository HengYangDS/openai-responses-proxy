# Tasks

## 1. Guidance

- [x] 1.1 State in `## Runners` of `docs/operations/forge-operations.md` how
      GitHub reports an unacquired hosted job and that the response is a rerun
      of the run's failed jobs, never a bypass of Admission (D1, D2). Done when
      the section names the annotation, the observed interval, and the rerun. It does on
      `ed600ac5`, with the rerun bounded to an attempt whose failures are all
      unacquired jobs (D3).
- [x] 1.2 Record the guidance in `## [Unreleased]` of `CHANGELOG.md`. Done when
      the entry names it. It does on `ed600ac5`.

## 2. Verification

- [x] 2.1 Run `mise run quick`, the governance session and
      `openspec validate --all --strict`. Done when each exits zero on the
      lane's last head that changes more than `tasks.md`; the full proof of
      the archived head covers the ticks after it. Each exits zero on
      `ed600ac5`.
- [x] 2.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer. Reviewed on 2026-12-09 at
      `bbccf992`: approve with changes, one Important finding (the rerun was
      broader than its safety rule) and seven Minor ones, all answered in
      `ed600ac5`.
- [x] 2.3 Re-read the supply immediately before the archive, and apply any
      move it admits first, with its lock and Changelog line, rerunning 2.1.
      Done when the reading reports no admissible move. The reading at
      2026-12-08T19:34:58Z reports none.
