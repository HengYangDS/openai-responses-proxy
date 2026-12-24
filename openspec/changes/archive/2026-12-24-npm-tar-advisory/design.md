# Design

## Context

Facts read on 2026-12-24 in the lane at `75a9addf`:

| Fact                      | Value                                                                             | Read                                              |
| ------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------------- |
| Chain                     | `@fission-ai/openspec` 2.4.2 -> `skills` 1.10.1 -> `tar` ^7.5.22 -> 7.5.24        | `npm ls tar skills`                               |
| Advisories                | 3 high entries, 22 `tar` advisories; ranges `<8.0.0` and `<8.0.2`                 | `npm audit --json`                                |
| First fixed `tar`         | 8.0.2, published 2026-11-28T06:01:26Z                                             | registry `time`                                   |
| OpenSpec                  | 2.4.2 is latest stable (2026-12-21T18:38:36Z); declares `skills` exactly `1.10.1` | `npm view`, `package-lock.json`                   |
| First `skills` on `tar` 8 | 1.11.0 (2026-12-14T05:33:37Z), `tar ^8.1.5`; latest 1.12.2 (2026-12-22T08:11:21Z) | registry `time`                                   |
| `tar` releases            | 8.1.12 (2026-12-21T02:14:37Z); 8.2.0 (2026-12-23T19:39:02Z)                       | registry `time`                                   |
| Release age               | 24 h, `.config/npm/npmrc` `min-release-age=1` day                                 | file                                              |
| Node                      | `skills` 1.12.2 declares `>=22.20.0`, the same as 1.10.1; mise selects 26.15.0    | `skills/package.json`, `.config/mise/config.toml` |

At 2026-12-24T08:50Z `skills` 1.12.2 and `tar` 8.1.12 are both older than
24 hours, so the age admits them without an exemption. `tar` 8.2.0 is younger
than a day; the selected npm's age setting resolves `^8.1.5` to 8.1.12.

## Goals / Non-Goals

**Goals:** A lock that `npm audit --json` reports free of vulnerabilities,
reached through npm's native `overrides` and the repository's own npm, with no
hand-edited integrity.

**Non-Goals:** No change to the proxy payload, its wire protocol, CLI, storage
or release identity; no change to the release age; no change to the OpenSpec
pin.

## Decisions

**D1 — Override `skills` to 1.12.2, not `tar` under `skills` 1.10.1.** The
override moves the package whose newer minor release declares compatibility
with `tar` 8 (`skills` 1.12.2 declares `tar ^8.1.5`), so npm resolves the
patched `tar` inside that declaration. Forcing `tar` 8.0.2 under `skills`
1.10.1 would override across the major boundary `skills` 1.10.1 declares
(`^7.5.22`) and would keep the older `skills`; npm's `overrides` allows it,
but it has no compatibility statement behind it. Downgrading
`@fission-ai/openspec` to 2.0.0 clears the audit but loses the 2.1 to 2.4
changes the repository adopted, so it is rejected. Upstream's own fix is a new
OpenSpec release whose `skills` dependency is 1.11.0 or later; none is
published.

`@fission-ai/openspec` 2.4.2 imports `getSupportedAgents`, `installSkills`,
`removeSkills` and `detectAgents` from `skills`. All four are exported by
`skills` 1.12.2's `dist/index.mjs`, checked in a throwaway copy with the
candidate lock; in that copy `openspec validate --all --strict` passed 10 of 10
items and `openspec list` succeeded. This is local proof of the tool path only.

**D2 — The override lives in `package.json` and the lock is written by the
selected npm.** `package.json` gains `"overrides": {"skills": "1.12.2"}` beside
`devDependencies`. `package-lock.json` is regenerated with
`npm install --package-lock-only --ignore-scripts` from the lane's mise-resolved
npm 12.2.3 under the repository's npm configuration (registry and release age
from `.config/npm/npmrc`), and not edited by hand. `npm ci --ignore-scripts`
and `npm audit signatures` run by `mise run bootstrap` must accept the lock.
The old `skills` 1.10.1 entry and its `tar` 7.5.24 entry leave the lock; no
other package changes version.

**D3 — The override is temporary.** When a release of `@fission-ai/openspec`
declares `skills` 1.11.0 or later, the next Change that takes that release
removes the `overrides` entry. Owner: the Change that updates
`@fission-ai/openspec`; next executable action: check
`npm view @fission-ai/openspec dependencies.skills` at that Change; review date:
2027-01-15, or earlier at that Change. This record is the exit condition; no
scheduled task is created.

**D4 — The close supply refresh runs in this Change.** Before archive the lane
runs `mise exec --locked -- uv lock --upgrade` and `mise exec --locked -- npm
update --package-lock-only` in the repository environment, reads what moved
from each lock's diff, and rewrites the reading with `mise run supply:write`, as
the release policy's close refresh requires. On 2026-12-24T11:38:17Z both locks
moved nothing and the rewritten reading records 0 moves due, 6 held, 46 rows,
with the image digest equal to its pinned value.
`tar` 8.2.0 passes the age at 2026-12-24T20:09Z (24 hours plus the 30-minute
buffer): a close before then keeps `tar` 8.1.12, and a close after it takes
whatever the refresh then reports.

## Risks / Trade-offs

- `@fission-ai/openspec` 2.4.2 pins `skills` exactly to 1.10.1, so the override
  deviates from its declaration; only the four functions above are imported and
  both CLI paths that the repository runs were exercised locally. The tool is a
  development dependency, and rollback is reverting `package.json` and
  `package-lock.json`.
- `tar` 8.1.12 is newer than the minimal 8.0.2; it is the latest release the
  24-hour age admits, and the advisory database reports none against it.
- The supply reader refreshes the npm lock with `npm update --package-lock-only`
  on a copy; with the override in `package.json` that refresh keeps the
  overridden resolution, which `mise run supply` verifies.

## Migration Plan

No runtime migration. Rollback: revert `package.json`, `package-lock.json` and
the changelog line.
