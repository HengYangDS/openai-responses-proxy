# Tasks

## 1. The GitLab address

- [x] 1.1 Add `api_root()` to `tools/release/publication/gitlab/observe.py` and route `tag_pipeline`, `collect` and
      `publish` through it. Done when a base given as the instance origin reaches the network only as
      `<origin>/api/v4`, and a foreign path is refused before any request.
- [x] 1.2 Keep `glab`'s host rule for a relative-URL installation, now computed from the completed root. Done when
      `glab_login` refuses `https://host/gitlab/api/v4` with the `private-token` remedy and still reads a login for
      the origin.

## 2. Inputs that name themselves

- [x] 2.1 Split each provider's combined input check into `github.preflight` and `gitlab.preflight`, each naming
      the condition it refuses, and have each `publish` call its own. Done when every refused input appears in the
      message, including a reused workspace's path.
- [x] 2.2 Make `both` run both preflights and resolve the GitLab credential before it publishes either peer. Done
      when a reused workspace or a foreign GitLab path leaves `_github` and `_gitlab_publish` uncalled.

## 3. The documents

- [x] 3.1 State the accepted `--gitlab-api-base` forms, the workspace rule and the two anchors' difference in
      `docs/operations/forge-operations.md`, and name the anchor `install` takes in `README.md`. Done when a reader
      of either command's own document can tell which file or address it expects.

## 4. Verification

- [x] 4.1 Run `mise run quick` and the full check; record the result with the Change's evidence.
- [x] 4.2 Exercise the two refusals on the real commands once, so the messages are seen rather than assumed.

## 5. The independent review

- [x] 5.1 Answer each review finding in code or in `design.md` D4, each code answer with a test that failed first.
      Done when an address with no host or an invalid port stops `both` before GitHub publishes, `gitlab` takes no
      `--credential` or `--trust`, and the publication tests pass.
- [ ] 5.2 Run the full proof on the commit that answers the review. Done when it passes on that commit.
