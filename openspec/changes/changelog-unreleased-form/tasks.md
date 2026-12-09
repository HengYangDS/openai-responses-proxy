# Tasks

## 1. Correct the section's record

- [x] 1.1 Move the `supply-refresh` bullet to the end of `### Changed`. Done
      when the four bullets stand in the order of their commits, which
      `git log -- CHANGELOG.md` shows, and no other text of the section
      changed.
- [x] 1.2 State the held releases of the `move-mise-to-2026-12-5` and
      `ethos-beta-14-supply` bullets as what their readings reported, each
      with its own time. Done when no bullet states as present fact a release
      that a later bullet moves, and every release name and reading time of
      those bullets is unchanged.

## 2. Take the close refresh's move

- [x] 2.1 Move `vars.renovate_image` to Renovate 45.20.4 with its index digest,
      pull that image, and re-run `mise run dependencies:check` and
      `dependencies:inspect` offline. Done when both exit zero against the
      pulled digest and `uv lock --upgrade` and `npm update --package-lock-only`
      are read to have moved nothing.
- [x] 2.2 Record the move in `## [Unreleased]`. Done when the new entry names
      the tag, the locks' inactivity and the releases still younger than the
      age, with the reading's time.

## 3. Verify

- [x] 3.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero and
      Prettier reports the file clean.
- [x] 3.2 Read `## [Unreleased]` whole as its reader. Done when no bullet
      contradicts another and the section's order matches its commits.
