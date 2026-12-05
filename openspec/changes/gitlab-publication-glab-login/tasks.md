## 1. Credential kind

- [ ] 1.1 Add `GLAB` to `CredentialKind` and map it to
      `Authorization: Bearer` in `_authentication_header` (D1). Done when the
      header test covers all three kinds and no kind can return no header.
- [ ] 1.2 Resolve the host from `--gitlab-api-base` and read glab's login with
      one `glab auth status --hostname <host> --show-token` call (D2, D3). Done
      when tests cover the keyring and configuration token lines, a nonzero
      exit, a missing token line and an empty value, and prove no raised
      message contains the token.
- [ ] 1.3 Select the token source by kind in `__main__._gitlab`: `glab` reads
      the resolver, `job-token` reads `CI_JOB_TOKEN`, `private-token` reads the
      product-scoped variable, and an absent token or trust still fails before
      any request (D3). Done when tests cover each kind and prove an exported
      `CI_JOB_TOKEN` cannot satisfy `glab`.

## 2. Documentation

- [ ] 2.1 Publish with `--gitlab-credential-kind glab` in
      `docs/operations/forge-operations.md` and state when each kind applies
      (D1–D3). Done when the runbook, its credential paragraph and the design
      say the same rule.
- [ ] 2.2 Record the change under `## [Unreleased]` in `CHANGELOG.md`. Done
      when governance and the prose gate pass.

## 3. Verification

- [ ] 3.1 Pass the pre-queue checks and every test package that the
      interpreter matrix runs, on this Change's implementation head. Done when
      each passes on the head named here; the full proof then runs on the
      archived head, whose only later additions are the tick and archive
      commits.
- [ ] 3.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer.

This Change's own archive follows as a lifecycle step, then the ETHOS full proof runs on that head and the lane
lands; none of that is a task. A Change never records its own archive, landing or lane retirement as a completed task.
