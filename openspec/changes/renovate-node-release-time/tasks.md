## 1. Policy

- [x] 1.1 Add the package rule that sends a `node-version` lookup to the GitHub releases of `nodejs/node`, keeping the
      versioning the Mise manager selects. Done when `mise run dependencies:check` validates the policy and exits 0.
- [x] 1.2 Add the regression to `tests/forge/test_dependency_proposals.py`: for each pinned toolchain whose datasource
      dates a release by a day, the policy overrides that datasource to the publisher's releases. Done when the test
      fails without the rule, passes with it, and the file's other tests pass.
- [x] 1.3 State the rule beside the release age in `docs/governance/release-and-change-policy.md` and amend
      `release-governance`'s `Dependency updates follow release age and kind` with its scenario. Done when
      `openspec validate --all --strict` passes and the prose gate exits 0.

## 2. Verification

- [x] 2.1 Read both sources of the pinned Node release and the rule's effect on its lookup. Done when nodejs.org dates
      26.15.0 at 2026-12-07T00:00:00Z, the publisher's release record states 2026-12-09T08:56:45Z, and the lookup under
      the rule asks `github-releases` for `nodejs/node`: the dry run read the first with the policy before the rule and
      the second from the release record, and under the rule the lookup names that datasource and package but cannot
      complete, because the anonymous GitHub API serves no GraphQL (`0 / 0`), so the credential-bearing maintenance run
      is where it reads the time.
- [x] 2.2 Run the repository's gates on the tree that is archived. Done when governance, prose, spelling,
      `mise run quick` and `nox -s quality` pass on it: all rc=0 on 50b8c402, quick 584 passed, and the full proof of
      the archived head follows the archive.
