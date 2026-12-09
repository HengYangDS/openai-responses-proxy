# Design

## Context

The supply reading `build/runtime/work/supply-reading/reading_from_repo.py`,
taken at 2026-12-09T00:19:29Z, reads every declared pin from its declaration,
each pin's newest stable release and its newest release past 24 hours 30
minutes, and refreshes uv's and npm's locks on dry runs at the declared age.
It reports four moves and three held releases.

| Input                                | Pinned  | Admitted, published                | Newest  |
| ------------------------------------ | ------- | ---------------------------------- | ------- |
| ty (`quality` group)                 | 1.2.0   | 1.3.0, PyPI 2026-12-07T21:34:53Z   | 1.3.0   |
| `jdx/mise-action`                    | 5.5.0   | 5.6.0, 2026-12-07T23:29:13Z        | 5.6.0   |
| Renovate image                       | 45.20.1 | 45.20.2, 2026-12-07T23:45:14Z      | 45.23.2 |
| uv lock: `pyinstaller-hooks-contrib` | 2026.10 | 2026.11, PyPI 2026-12-07T23:34:24Z | 2026.11 |

Held: Python 3.14.11 for both the development runtime and the release image
(published 2026-12-08T15:41:14Z, past the age from 2026-12-09T16:11:14Z), and
every Renovate release after 45.20.2, through 45.23.2. The npm lock refresh
moves nothing, every image digest matches its tag, and Mise 2026.12.5 is
current with the GitLab macOS runner's own Mise reading 2026.12.5.

## Goals / Non-Goals

**Goals:** each of the four inputs moves to its admitted release, and a reading
taken immediately before the archive reports no admissible move.

**Non-Goals:** changing the release age, the refresh rule, the Mise release
that CI installs, or any product behavior.

## Decisions

### D1. Move the action's commit pin, not the Mise it installs

`githubActions.mise` pins the action by its commit, with the release in a
comment that the reading parses. The tag `v5.6.0` resolves to commit
`138657d3802327733c2c415677eb495ff96a46ca` (GitHub's ref API). The workflows
pass `version: #Toolchains.miseVersion`, derived from the GitLab image's tag,
so the action installs Mise 2026.12.5 with either action release, and
`min_version` stays 2026.12.5. 5.6.0's one addition is an experimental
`cache_tasks` input, default `false`; the workflows do not set it, so the
action's behavior for these jobs is the 5.5.0 behavior plus its fixes. The
workflows are projections, so they are re-rendered from the CUE declaration
with `python -m tools.ci.project --write`, never edited.

### D2. Run the quality session after the ty move

ty is the type checker of the `quality` session and runs with every rule as an
error. ty 1.3.0's notes list one breaking change, Django model inference, which
this repository neither depends on nor imports, and bundle newer Typeshed
stubs. A newer checker can report diagnostics the old one did not, so the
quality session runs on the moved lock before the proof is queued.

### D3. Take the lock move that the refresh reports

`pyinstaller-hooks-contrib` is pinned only by the lock, as a dependency of
`pyinstaller` in the `release` group. `uv lock --upgrade` under the declared
`exclude-newer` moves it; the lock's own diff is read for removals as well as
moves, and the Change records each line that moved.

### D4. Pin Renovate's index digest, read with the native inspector

`docker buildx imagetools inspect ghcr.io/renovatebot/renovate:45.20.2`
reports index digest
`sha256:b4ee41f3512641ce605a2d87aa4be6a99761ea01ab93b89fd62445c278544ed7`. The
pin carries tag and digest together, and the image is pulled locally at that
digest because the dependency-policy tasks run `docker --pull=never`.

## Risks / Trade-offs

- [ty 1.3.0 reports a new diagnostic] → the quality session runs before the
  proof; a new diagnostic is fixed at its owner or the move is held, never
  suppressed.
- [a Renovate release passes the age before the archive] → the reading is taken
  again immediately before the archive. 45.20.3 passes at
  2026-12-09T01:20:52Z; a later reading moves Renovate again, tag and digest,
  before the archive.
- [mise-action 5.6.0 changes job behavior] → only the experimental
  `cache_tasks` input is new and it defaults off; the landing's own GitHub run
  exercises every job that uses the action, and this Change claims no hosted
  result before then.
