# Tasks

## 1. Correct the guide

- [ ] 1.1 State in `docs/operations/forge-operations.md`, after the `both`
      example, that `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` and
      `RELEASE_ASSET_TRUST` carry the allowed-signers text rather than a path,
      and that `verify` takes its anchors as paths. Done when the paragraph says
      so and names the refusal that a path produces.
- [ ] 1.2 State in the `verify` paragraph that its isolated repository reads no
      Git configuration, so each Git URL must fetch without a credential helper.
      Done when the paragraph names the two kinds of URL that do and no longer
      says, without that limit, that the fetch uses the caller's Git transport.
- [ ] 1.3 Add a `### Fixed` entry under `## [Unreleased]` in `CHANGELOG.md` for
      the guide's correction. Done when the entry is present and the section
      keeps its Keep a Changelog shape.

## 2. Refresh the supply

- [ ] 2.1 Move every declared pin and both locks to their newest stable
      releases past the 24-hour and 30-minute age. Done when a reading from the
      declarations and dry runs of both locks report no admissible move, and a
      `### Changed` entry names each move, each release still younger than the
      age, and the release that 8.0.4's refresh missed.

## 3. Verify the repository's gates

- [ ] 3.1 Run governance, Vale, codespell, Nox quality and
      `openspec validate --all --strict` on the Change's head. Done when each
      exits zero.
- [ ] 3.2 Read one independent review of the Change. Done when every Important
      finding is answered.
