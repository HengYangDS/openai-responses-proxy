# Tasks

## 1. Move the Renovate pin

- [x] 1.1 Move `vars.renovate_image` in `.config/mise/config.toml` to
      `ghcr.io/renovatebot/renovate:45.16.3@sha256:6c84e7e5…`. Done when the
      line carries that tag and digest.
- [x] 1.2 Update the Unreleased sentence in `CHANGELOG.md`. Done when it names
      45.16.3 and the releases still younger than the age.
- [x] 1.3 Pull the pinned digest and run `mise run dependencies:check` and
      `mise run dependencies:inspect`. Done when both exit zero offline.

## 2. Verify the Change

- [x] 2.1 Run `mise run quick`, the governance and quality sessions, and
      `openspec validate --all --strict`. Done when each exits zero.
