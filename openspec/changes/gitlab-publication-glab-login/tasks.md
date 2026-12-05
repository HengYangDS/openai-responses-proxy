## 1. Credential kind

- [x] 1.1 Add `GLAB` to `CredentialKind` and map it to
      `Authorization: Bearer` in `_authentication_header` (D1). Done when the
      header test covers all three kinds and no kind can return no header.
      Evidence: 3822c60b;
      `test_credentials.py::test_credential_kind_selects_one_exact_gitlab_authentication`
      pins the header of every kind.
- [x] 1.2 Resolve the host from `--gitlab-api-base` and read glab's login with
      one `glab auth status --hostname <host> --show-token` call (D2, D3). Done
      when tests cover the keyring and configuration token lines, a nonzero
      exit, a missing token line and an empty value, and prove no raised
      message contains the token. Evidence: 3822c60b, refined in e3ce882e;
      `test_credentials.py::test_glab_login_reads_the_login_from_any_source_glab_names`,
      `test_glab_login_fails_closed_without_a_login` and
      `test_glab_login_never_prints_credentials_from_the_api_base`.
- [x] 1.3 Select the token source by kind in `__main__._gitlab`: `glab` reads
      the resolver, `job-token` reads `CI_JOB_TOKEN`, `private-token` reads the
      product-scoped variable, and an absent token or trust still fails before
      any request (D3). Done when tests cover each kind and prove an exported
      `CI_JOB_TOKEN` cannot satisfy `glab`. Evidence: e3ce882e;
      `test_commands.py::test_gitlab_command_stops_when_glab_holds_no_login` and
      `test_credentials.py::test_glab_login_refuses_a_login_glab_takes_from_the_environment`.

## 2. Documentation

- [x] 2.1 Publish with `--gitlab-credential-kind glab` in
      `docs/operations/forge-operations.md` and state when each kind applies
      (D1–D3). Done when the runbook, its credential paragraph and the design
      say the same rule. Evidence: 3822c60b.
- [x] 2.2 Record the change under `## [Unreleased]` in `CHANGELOG.md`. Done
      when governance and the prose gate pass. Evidence: 3822c60b.

## 3. Verification

- [x] 3.1 Pass the pre-queue checks and every test package that the
      interpreter matrix runs, on this Change's implementation head. Done when
      each passes on the head named here; the full proof then runs on the
      archived head, whose only later additions are the tick and archive
      commits. Evidence: e3ce882e — governance, `openspec validate --strict` and
      `nox -s quick` pass; `nox -s tests-3.14`: 3016 passed, 5 skipped, 109
      deselected in 171.50 s.
- [x] 3.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer. Evidence: e3ce882e answers
      all 11 findings in code, tests and design (D2, D3).

This Change's own archive follows as a lifecycle step, then the ETHOS full proof runs on that head and the lane
lands; none of that is a task. A Change never records its own archive, landing or lane retirement as a completed task.
