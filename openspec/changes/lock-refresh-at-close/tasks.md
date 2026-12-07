# Tasks

## 1. State the lock refresh

- [x] 1.1 Add the lock refresh to the paragraph "Every change refreshes the
      supply at its close" in `docs/governance/release-and-change-policy.md`.
      Done when it names `mise exec --locked -- uv lock --upgrade` and
      `mise exec --locked -- npm update --package-lock-only` as the environment
      that makes each read the declared age, says that what moved is read from
      each lock's diff for removals as well as moves rather than from npm's
      `--dry-run`, says that the refresh never lowers a version an earlier
      change admitted younger than the age, and says why reading the pins alone
      is not enough.
- [x] 1.2 Name the lock refresh in the close order of a source-only Change in
      `CONTRIBUTING.md`. Done when the order's first step covers the declared
      pins and both locks.
- [x] 1.3 Modify the requirement "Dependency updates follow release age and
      kind" of `release-governance`. Done when its close paragraph and the
      scenario "A Change reaches its close" include the lock refresh, and
      `openspec validate lock-refresh-at-close --strict` passes.
- [x] 1.4 Add a `### Changed` entry under `## [Unreleased]` in `CHANGELOG.md`
      for the rule. Done when the entry is present and the section keeps its
      Keep a Changelog shape.

## 2. Refresh the supply

- [x] 2.1 Move every declared pin to its newest stable release past the 24-hour
      release age plus Renovate's 30-minute buffer, and refresh uv's and npm's
      locks at their own age in the repository's environment. Done when a
      reading of the declarations reports no admissible move, both refreshes run
      again shortly before the archive leave their locks unchanged, no lock
      lowers a version an earlier change admitted, and the Changelog names every
      move.

## 3. Verify the repository's gates

- [x] 3.1 Run governance, Vale, codespell, Nox quality and
      `openspec validate --all --strict` on the Change's head. Done when each
      exits zero.
- [x] 3.2 Read one independent review of the Change. Done when every Important
      finding is answered.
