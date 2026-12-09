# Tasks

## 1. Correct the section's record

- [x] 1.1 Move the `supply-refresh` bullet to the end of `### Changed`. Done
      when the bullets stand in the order of their commits, which
      `git log -- CHANGELOG.md` shows, and the move changed no other text.
- [x] 1.2 State the held releases of the `move-mise-to-2026-12-5`,
      `ethos-beta-14-supply` and `supply-refresh` bullets as what their named
      supply readings reported, in the past tense with each reading's time,
      and say that the oldest moves the local tasks to Renovate 45.19.0. Done
      when no bullet states as present fact a release that a later bullet
      moves, and every release name and reading time of those bullets is
      unchanged.
- [x] 1.3 Add to `CONTRIBUTING.md`'s changelog rules that a new entry is
      appended at the end of its type and that a held list is stated as what
      its named reading reported. Done when the Release section carries both
      rules and the governance session passes.

## 2. Take the close refresh's move

- [x] 2.1 Move `vars.renovate_image` to Renovate 45.20.4 with its index digest,
      pull that image, re-run `mise run dependencies:check` and
      `dependencies:inspect` offline, and run `uv lock --upgrade` and
      `npm update --package-lock-only`. Done when both tasks exit zero against
      the pulled digest and neither lock refresh changes its lock (logs
      `dependencies*-45.20.4.log` and `lock-*-20261209T061831Z.log`).
- [x] 2.2 Record the move in `## [Unreleased]`. Done when the new entry names
      the tag, the locks' inactivity and, in the past tense with its time, what
      the close supply reading held back.
- [x] 2.3 Take a supply reading immediately before the archive. Done when it
      admits no move, or the move is taken and recorded as in 2.1 and 2.2
      (reading of 2026-12-09T06:24:31Z: no move).

## 3. Verify

- [x] 3.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero on the head
      and Prettier reports `CHANGELOG.md`, `CONTRIBUTING.md` and this Change's
      files clean.
- [x] 3.2 Read `## [Unreleased]` whole as its reader. Done when no bullet
      contradicts another, no held list reads as present fact, and the
      section's order matches its commits.
