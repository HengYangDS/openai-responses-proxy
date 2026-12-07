# Tasks

## 1. Correct the guide

- [x] 1.1 State in `docs/operations/forge-operations.md`, after the `both`
      example, which commands read `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` and
      `RELEASE_ASSET_TRUST`, that both carry the allowed-signers text rather
      than a path, and that `verify` takes its anchors as paths. Done when the
      paragraph says so and names the two refusals a path produces,
      `GitHub release tag signature is invalid` and
      `release asset signature is invalid`.
- [x] 1.2 State in the `verify` paragraph that its isolated repository reads
      none of the caller's Git configuration, so each Git URL must fetch without
      a credential helper. Done when the paragraph names the kinds of URL that
      do, the Git SSH settings that do not apply, and the other causes of the
      same failure reason, and no longer says without that limit that the fetch
      uses the caller's Git transport.
- [x] 1.3 Add a `### Fixed` entry under `## [Unreleased]` in `CHANGELOG.md` for
      the guide's correction. Done when the entry is present and the section
      keeps its Keep a Changelog shape.

## 2. Refresh the supply

- [x] 2.1 Move every declared pin and both locks to their newest stable
      releases past the 24-hour release age plus Renovate's 30-minute buffer.
      Done when a reading from the declarations and dry runs of both locks
      report no admissible move, and a `### Changed` entry names each move, each
      release still younger than the age, and the release that 8.0.4's refresh
      missed. Evidence: reading
      `build/ethos/proxy-864c4964/supply-read-20261207b.json`, read at
      2026-12-07T06:35:04Z over 46 pins, moved Renovate to 45.16.1; 45.16.2
      through 45.17.1 and Mise 2026.12.4 are younger than the age until
      2026-12-07T11:35:15Z at the earliest. `uv lock --upgrade --dry-run` moved
      `virtualenv` to 21.16.0 and reports no change after it; the npm lock
      dry run reports it up to date.

## 3. Verify the repository's gates

- [x] 3.1 Run governance, Vale, codespell, Nox quality,
      `openspec validate --all --strict`, `mise run dependencies:check` and
      `mise run dependencies:inspect` on the Change's head. Done when each exits
      zero. Evidence at `a20e9664`: each gate `rc=0` and 10 of 10 validated; the
      commit after it changes only this checklist.
- [x] 3.2 Read one independent review of the Change. Done when every Important
      finding is answered. It found one Important, answered in `a20e9664`:
      `bundle` reads only `RELEASE_ASSET_TRUST`, so the guide now names which
      commands read each variable. Its eight Minor findings are answered too:
      the proposal links the guide by path text, since the archive moves it; the
      guide names the Git SSH settings that do not apply, narrows "no Git
      configuration" to the caller's, and names the other causes of the failure
      reason; the supply is read again before the archive; the design states the
      drift risk plainly and names 8.0.4's publication as its measurement; and
      3.1 runs the two dependency-policy tasks.
