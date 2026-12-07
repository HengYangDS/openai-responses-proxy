# Tasks

## 1. State the lock refresh

- [ ] 1.1 Add the lock refresh to the paragraph "Every change refreshes the
      supply at its close" in `docs/governance/release-and-change-policy.md`.
      Done when it names `uv lock --upgrade` and
      `npm update --package-lock-only`, says that they apply the release age
      themselves and that what moved is read from each lock's diff, not from
      npm's `--dry-run`, and says why reading the pins alone is not enough.
- [ ] 1.2 Name the lock refresh in the close order of a source-only Change in
      `CONTRIBUTING.md`. Done when the order's first step covers the declared
      pins and both locks.
- [ ] 1.3 Modify the requirement "Dependency updates follow release age and
      kind" of `release-governance`. Done when its close paragraph and the
      scenario "A Change reaches its close" include the lock refresh, and
      `openspec validate lock-refresh-at-close --strict` passes.
- [ ] 1.4 Add a `### Changed` entry under `## [Unreleased]` in `CHANGELOG.md`
      for the rule. Done when the entry is present and the section keeps its
      Keep a Changelog shape.

## 2. Refresh the supply

- [ ] 2.1 Move every declared pin to its newest stable release past the 24-hour
      release age plus Renovate's 30-minute buffer, and refresh both locks under
      their own age. Done when a reading of the declarations reports no
      admissible move and both refreshes, run again shortly before the archive,
      leave their locks unchanged, and the Changelog names every move.

## 3. Verify the repository's gates

- [ ] 3.1 Run governance, Vale, codespell, Nox quality and
      `openspec validate --all --strict` on the Change's head. Done when each
      exits zero.
- [ ] 3.2 Read one independent review of the Change. Done when every Important
      finding is answered.
