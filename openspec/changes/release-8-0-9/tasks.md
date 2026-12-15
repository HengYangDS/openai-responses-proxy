# Tasks

## 1. Record the release

- [ ] 1.1 Set `VERSION` to 8.0.9. Done when `tools.release.metadata
      --prepare-release` accepts it.
- [ ] 1.2 Replace `## [Unreleased]` with `## [8.0.9] - 2026-12-15` in
      `CHANGELOG.md`, stating what the three archived Changes changed and what
      the supply refresh moved.
- [ ] 1.3 Take the reader's two moves at the release head (D1): `cyclopts` 5.7.6
      with uv's lock refreshed, and the Renovate image 45.32.4 by digest. Done
      when `mise run supply` reports no move for either.
- [ ] 1.4 Move the `cpython-3.14.11` build to 20261211 in `mise.lock` through
      `mise lock` (D2). Done when every declared platform names the new build
      with a checksum and `mise run bootstrap` succeeds.
- [ ] 1.5 Rewrite the reading with `mise run supply:write` (D4). Done when the
      reading names the versions the tree holds.
- [ ] 1.6 Run the predecessor fixture's admission against the published 8.0.8
      asset (D3). Done when `admitted_predecessor` passes under pytest.

## 2. Verify

- [ ] 2.1 Run `tools.release.metadata --prepare-release`, governance, ruff,
      `ruff format --check`, `openspec validate --all --strict`, the dependency
      gates the pin moves trigger and `mise run quick`.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it.
- [ ] 2.3 Run `mise run check` under one host ticket on the head this record
      closes, then archive and prove the archive head.

## 3. Publish and verify

- [ ] 3.1 Bind `v8.0.9` to the accepted head with `ethos land --release` and
      publish the tag to both Forges. Done when each Forge holds the tag and its
      tag run passes.
- [ ] 3.2 Build the bundle from the release head, create both Releases with
      `both --gitlab-credential-kind glab`, and read them back with
      `verify --json`. Done when it prints `"verified":true` with
      `"tree_equal":true`.
