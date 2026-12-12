# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it. `v8.0.6` is at `cd736e2e`; `dev` is at
`85320439`, 7 commits later.

Measured in the lane at `85320439` on 2026-12-12 (times UTC):

| Fact                | Value                                                                                                                         | How it was read                                                  |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Delta since 8.0.6   | 21 files, +794/−69; `src/` and `pyproject.toml` unchanged                                                                     | `git diff --stat v8.0.6..HEAD` and `-- src pyproject.toml`       |
| Supply moves due    | cyclopts 5.7.3→5.7.4, filelock 4.4.2→4.5.0, ruff 0.17.6→0.17.7, ty 1.3.0→1.4.0, Renovate 45.25.3→45.28.5, 3 `uv.lock` entries | `mise run supply` at 2026-12-11T23:34:06Z; filelock at 23:48:31Z |
| Held inside the age | cyclopts 5.7.5 and Renovate 45.30.2 are newer than the admitted release                                                       | the recorded reading at 2026-12-11T23:50:28Z                     |
| Declared age        | `1 day, 0:30:00`                                                                                                              | `.config/mise/config.toml` `minimum_release_age`                 |

## Goals / Non-Goals

**Goals:**

- Record 8.0.7 on a head that passes every release gate, with both Forges holding one signed tag and one verified
  bundle for it.

**Non-Goals:**

- No proxy behaviour change, and no change to the supported Python line, `requires-python`, the command line or the
  installed payload's format; no installation or service lifecycle.

## Decisions

**D1 — The release records the release-tooling fix; the payload moves only by the supply refresh.** The Change
`publication-input-contracts` is not part of the installed asset, so the people who install or run the proxy gain
the cyclopts patch; the people who release the proxy gain the input validation and the named refusals.

**D2 — The five admissible moves are taken, and the newer releases inside the age stay recorded as held.** The policy
asks a release to move each pin to its newest stable release past the age plus Renovate's 30-minute buffer; the
reading then keeps cyclopts 5.7.5 and Renovate 45.30.2 as the next candidates.

**D3 — The predecessor check runs against 8.0.6's published asset, before the proof.** A change that sets a new
`VERSION` must show that the previous release's asset still admits.

**D4 — One signed annotated tag on the accepted head, published to each Forge independently; one assembler builds the
bundle.** GitHub's tag pipeline's `release-assets` job runs `tools.release.artifact assemble … --sign` and attests
it; GitLab's `verify-release-tag` job checks the tag's metadata and signature and builds nothing. Both Releases are
then created from that one verified bundle with `both --gitlab-credential-kind glab` and read back with
`verify --json`.

## Risks / Trade-offs

**R1 — The release carries almost no user-visible change.** Its value is that the next release runs the corrected
publisher, and the release record and tag make that auditable.

**R2 — Two newest releases wait.** cyclopts 5.7.5 and Renovate 45.30.2 are inside the release age; the reading
records them so the next refresh moves them.

## Review

Written by task 2.2.
