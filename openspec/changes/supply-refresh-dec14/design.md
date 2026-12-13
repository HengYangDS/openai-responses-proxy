# Design

## Context

| Reading                        | Time (UTC)           | Moves due | Held |
| ------------------------------ | -------------------- | --------- | ---- |
| Release 8.0.8's last write     | 2026-12-13T13:31:56Z | 0         | 5    |
| Root, after the runner upgrade | 2026-12-13T21:46:20Z | 5         | 4    |
| This lane, before any move     | 2026-12-13T22:11:46Z | 5         | 4    |

The five moves are `filelock` 4.5.1 → 4.5.2 (published 2026-12-12T17:44:35Z),
`@fission-ai/openspec` 2.4.0 → 2.4.1, Renovate 45.30.4 → 45.30.9, the GitLab Mise
image 2026.12.5 → 2026.12.7, and two `uv.lock` entries (`python-discovery`
1.9.11 → 1.9.12, `virtualenv` 21.17.4 → 21.17.5). `filelock` 4.5.3 was published
2026-12-13T04:21:29Z and passes the age with Renovate's buffer at 04:51:29Z on
2026-12-14.

After the moves, the reading written at 2026-12-13T22:20:09Z reports no move and
four held releases: `cyclopts` 5.7.6 (published 2026-12-13T16:41:40Z), `filelock`
4.5.3, Renovate 45.32.3 (published 2026-12-13T20:45:01Z) and ETHOS, which has no
stable release. The npm lock's refresh also moved `skills` 1.9.0 → 1.9.1, which
OpenSpec 2.4.1 requires; it was published 2026-11-27T05:08:25Z, its only lifecycle
script is `prepare` (not run on install), and `npm audit` reports the same three
advisories for the lock before and after this Change.

## Goals / Non-Goals

**Goals:** every admitted move lands, `min_version` names the Mise that every runner
now runs, and a reading taken immediately before the archive reports no move.

**Non-Goals:** changing the release age or the reader; any source or product change;
a release or an installation.

## Decisions

### D1. Lift the Mise hold by reading the runner, not by declaring it away

The reading held Mise because the GitLab macOS runner's Homebrew Mise trailed the
image. On 2026-12-14 the owner chose to upgrade the runner. It was upgraded with
Homebrew in the guest while no CI job ran there, and it reads
`2026.12.7 macos-arm64 (2026-12-12)` from `/opt/homebrew/bin/mise`. The runner
configuration for this project puts `/opt/homebrew/bin` first on the job's `PATH`,
so the macOS job resolves that binary. The reader then lists the image as a move
instead of a hold; nothing in `policy.toml` changes.

### D2. Move the image, `miseVersion` and `min_version` together

The image tag carries the release, `miseVersion` derives from the tag, and
`min_version` is the floor. All three read 2026.12.7 after this Change, which is not
above the Mise of any runner (D1). `jdx/mise-action` stays at its pin: a Mise release
changes neither the action's code nor the image it installs.

### D3. Take every admitted move in this Change

The close refresh takes each declared input to its newest release past the age.
`filelock` moves to 4.5.2, not 4.5.3, if 4.5.3 is still inside the age when the
reading is written; the reading is taken again before the archive and any move it
then names lands here.

### D4. Pin the registry's index digest

`docker buildx imagetools inspect` reports `sha256:84fba520…` for
`ghcr.io/jdx/mise:2026.12.7-debian` and `sha256:c629fe4d…` for
`ghcr.io/renovatebot/renovate:45.30.9`; the pins carry those index digests, as every
other image pin does.

## Risks / Trade-offs

- [another repository's macOS job relies on Mise 2026.12.5 in the shared guest] →
  the upgrade happened while the guest ran no job; 2026.12.5 stays in Homebrew's
  Cellar, and each repository's next pipeline is its own acceptance.
- [a newer Renovate validator rejects the repository's configuration] →
  `dependencies:check` and `dependencies:inspect` run offline on the new pin.
- [the uv lock moves more than the reading named] → the lock diff is read, and the
  reading after the moves lists no lock row.
