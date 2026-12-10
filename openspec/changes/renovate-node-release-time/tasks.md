## 1. Policy

- [ ] 1.1 Add the package rule that sends a `node-version` lookup to the GitHub releases of `nodejs/node`, keeping the
  versioning the Mise manager selects. Done when `mise run dependencies:check` validates the policy and exits 0.
- [ ] 1.2 Add the regression to `tests/forge/test_dependency_proposals.py`: for each pinned toolchain whose datasource
  dates a release by a day, the policy overrides that datasource to the publisher's releases. Done when the test
  fails without the rule, passes with it, and the file's other tests pass.
- [ ] 1.3 State the rule beside the release age in `docs/governance/release-and-change-policy.md` and amend
  `release-governance`'s `Dependency updates follow release age and kind` with its scenario. Done when
  `openspec validate --all --strict` passes and the prose gate exits 0.

## 2. Verification

- [ ] 2.1 Run Renovate's candidate calculation for this policy against the registry side. Done when Node 26.15.0 reads
  its publisher's time 2026-12-09T08:56:45Z and no lookup dates a release at midnight UTC.
- [ ] 2.2 Run the repository's checks on the lane head. Done when `mise run check` passes, or its full proof does on
  the archived head.
