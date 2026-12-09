# Tasks

## 1. Take the move the reading admits

- [ ] 1.1 Move `vars.renovate_image` to Renovate 45.20.5 with its index
      digest, pull that image, re-run `mise run dependencies:check` and
      `dependencies:inspect` offline, and run `uv lock --upgrade` and
      `npm update --package-lock-only`. Done when both tasks exit zero against
      the pulled digest and neither lock refresh changes its lock (logs
      `pull-45.20.5.log`, `dependencies-check-45.20.5.log`,
      `dependencies-inspect-45.20.5.log`, `lock-uv-upgrade-<time>.log`,
      `lock-npm-update-<time>.log`).
- [ ] 1.2 Record the move at the end of `## [Unreleased]`'s `### Changed`.
      Done when the entry names the tag, the locks' inactivity and, in the
      past tense with its time, what the reading of 2026-12-09T08:34:27Z held
      back.
- [ ] 1.3 Take a supply reading immediately before the archive. Done when it
      admits no move, or the move is taken and recorded as in 1.1 and 1.2.

## 2. Verify

- [ ] 2.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero on the
      head and Prettier reports `CHANGELOG.md` and this Change's files clean.
- [ ] 2.2 Read `## [Unreleased]` whole as its reader. Done when no entry
      contradicts another, no held list reads as present fact, and the
      section's order matches its commits.
