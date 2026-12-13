# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it.

| Fact              | Value                                                                                                                                                                             | How it was read                                                                 |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Delta since 8.0.7 | 53 commits, 64 files, +2239/−117; no `src/` file; `pyproject.toml` moves `cyclopts` 5.7.4→5.7.5 and `filelock` 4.5.0→4.5.1                                                        | `git rev-list --count`, `git diff --stat`, `git diff --name-only` at `ce2d0fac` |
| Supply read       | 2 moves due at 2026-12-13T13:00:45Z (`uv` 0.13.14→0.13.15, Renovate 45.30.2→45.30.3); 45.30.4 crossed the age before the write, which records 0 moves due and 5 held at 13:31:56Z | `mise run supply` in the lane                                                   |
| Declared age      | `1 day, 0:30:00`                                                                                                                                                                  | `.config/mise/config.toml` `minimum_release_age`                                |

The recorded reading and the held list are filled from the write at the release head, in task 1.3.

## Goals / Non-Goals

**Goals:**

- Record 8.0.8 on a head that passes every release gate, with both Forges holding one signed tag and one verified
  bundle for it.

**Non-Goals:**

- No proxy behaviour change (no `src/` file changed), no change to `requires-python`, the command line, the
  installed payload's format, or the service lifecycle; no installation.

## Decisions

**D1 — The release records six Changes, and the payload moves only by two runtime dependency releases.** `cyclopts`
5.7.5 and `filelock` 4.5.1 arrived through the close supply refreshes inside the range; the `filelock` import at
`src/openai_responses_proxy/cli/application.py` is frozen into the native asset, so the people who run the proxy
receive those two releases and nothing else. The rest of the range is tests, CI, tooling and documents.

**D2 — Both admissible moves are tooling-only and admitted by this Change's own evidence.** `uv` is the build and
lock tool the mise config pins, and the Renovate image is the dependency tooling's pinned digest; neither ships in
the asset. This Change admits them on the evidence that the refreshed pins and lock pass `mise run quick`,
`nox -s governance`, `openspec validate --all --strict` and both dependency tasks offline against the pulled image,
and that neither changes an interface this repository calls.

**D3 — The predecessor check runs against 8.0.7's published asset, before the proof.** A change that sets a new
`VERSION` must show that the previous release's asset still admits.

**D4 — One signed annotated tag on the accepted head, published to each Forge independently; one assembler builds
the bundle.** GitHub's tag pipeline assembles and signs the asset and attests it; GitLab's tag job verifies the tag
and builds nothing. Both Releases are created from that one verified bundle with `both --gitlab-credential-kind
glab` and read back with `verify --json`, which is the completion criterion.

## Risks / Trade-offs

**R1 — The release carries almost no user-visible change.** Its value is that the next release runs the corrected
toolchain and documents, and the record and tag make that auditable.

**R2 — Releases newer than the age wait.** The recorded reading names them so the next refresh moves them.
