# Tasks

## 1. Correct the section's record

- [ ] 1.1 Move the `supply-refresh` bullet to the end of `### Changed`. Done
      when the four bullets stand in the order of their commits, which
      `git log -- CHANGELOG.md` shows, and no other text of the section
      changed.
- [ ] 1.2 State the held releases of the `move-mise-to-2026-12-5` and
      `ethos-beta-14-supply` bullets as what their readings reported, each
      with its own time. Done when no bullet states as present fact a release
      that a later bullet moves, and every release name and reading time of
      those bullets is unchanged.

## 2. Verify

- [ ] 2.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero and
      Prettier reports the file clean.
- [ ] 2.2 Read `## [Unreleased]` whole as its reader. Done when no bullet
      contradicts another and the section's order matches its commits.
