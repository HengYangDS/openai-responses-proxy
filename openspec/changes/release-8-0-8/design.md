# Design

## Context

`VERSION` owns the release identity and `CHANGELOG.md` carries one released section per tag. The release commit is
the first commit that names its own version, and the tag binds it.

| Fact              | Value                                                                                                                                                                             | How it was read                                                                 |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Delta since 8.0.7 | 53 commits, 64 files, +2239/−117; no `src/` file; `pyproject.toml` moves `cyclopts` 5.7.4→5.7.5 and `filelock` 4.5.0→4.5.1                                                        | `git rev-list --count`, `git diff --stat`, `git diff --name-only` at `ce2d0fac` |
| Supply read       | 2 moves due at 2026-12-13T13:00:45Z (`uv` 0.13.14→0.13.15, Renovate 45.30.2→45.30.3); 45.30.4 crossed the age before the write, which records 0 moves due and 5 held at 13:31:56Z | `mise run supply` in the lane                                                   |
| Declared age      | `24h` in the declaration, `1 day, 0:30:00` after the reader's 30-minute buffer                                                                                                    | `.config/mise/config.toml` `minimum_release_age` and `tools/quality/supply.py`  |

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

**R2 — A release waits on the age or on the runner.** filelock 4.5.3, OpenSpec 2.4.1 and Renovate 45.32.2
wait on the age; mise 2026.12.7 waits because the GitLab runner runs 2026.12.5, which the reading records as
`runner_error`. The next refresh moves each when its own condition clears.

## Review

One independent review read the Change at `ea1b5989` — a fresh agent that had not seen it — and returned two
Important findings, three Minor and two Nit. The Important findings changed the record; the others are answered
where they name a document.

### Important

1. **The record held `mise` for the wrong reason.** `CHANGELOG.md`, `proposal.md` and this design called
   `mise 2026.12.7` younger than the age. The reading's row carries `runner`: `2026.12.5` and `runner_error`:
   "runner runs 2026.12.5, image wants 2026.12.7" (`tools/quality/supply.py:238-252`), so the image waits on the
   GitLab runner, not on the age. Answered: the changelog and proposal split the holds by cause, and R2 above
   states both.
1. **The changelog did not record the payload's runtime move.** `cyclopts` 5.7.4→5.7.5 and `filelock` 4.5.0→4.5.1
   arrived inside the range (`pyproject.toml:14-15`, `uv.lock`), and both are frozen into the native asset, so the
   payload differs from 8.0.7's beyond `VERSION`. Answered: a new `Changed` entry names the two packages and the
   payload effect.

### Minor

- The `required-version` key lives in `.config/mise/uv.toml:1`, not in `uv.lock`; the changelog entry now names the
  file.
- The declared age is `24h`; the 30 minutes are the reader's buffer in `tools/quality/supply.py`. The design's table
  row now names both sources.
- The proposal now records the two-step Renovate move: 45.30.3 named by the 13:00:45Z read, 45.30.4 taken when it
  crossed the age before the write.

### Nit

- The 13:00:45Z read and the 13:32:30Z exit rest on the session log. Both are kept in the root repository's
  `build/ethos/proxy-358ac825/` as `supply-read-13-00-45.log` and `supply-read-13-32-30.log`, named in task 1.3.
- The gates were measured on `3e85205c`, before these answers. They are re-run on the head that carries this
  section, and task 2.1 records that run.
