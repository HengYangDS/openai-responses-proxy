# Proposal

## Why

`release-governance` requires every Change to read its declared supply before it is archived and to move each pin
that has passed the release age. On 2026-12-10 three Changes archived without that read —
`performance-budgets`, `renovate-node-release-time` and `reproducible-bundles` — and nothing failed. The procedure
lived in prose and in an untracked reader under `build/`, so its omission was invisible while every gate stayed
green. Measured at 2026-12-10T07:09:06Z, four pins were already past their line before the day's first archive:
filelock 4.3.3 → 4.4.1 (line 2026-12-10T04:42:02Z), Python 3.14.10 → 3.14.11 at `[tools]` and at the release image
(line 2026-12-09T16:11:14Z), and Renovate 45.20.7 → 45.24.2 (line 2026-12-09T06:16:55Z).

## What Changes

- A tracked reader, `tools/quality/supply.py`, replaces the untracked script. It derives the age from Mise's one
  declaration instead of a hardcoded 24 hours and 30 minutes, and it reports what is due, writes a reading, or checks
  one offline.
- `mise run supply` reports every declared pin and exits nonzero while a move is due; `mise run supply:write`
  records `.config/checks/supply/reading.json`.
- A repository check fails while the reading disagrees with the declarations, records an unapplied move, or is older
  than an active Change's creation.
- The four overdue moves land here, with uv's and npm's locks refreshed under the age, and the reading is written
  once they do.
- `release-governance`'s close scenario states the recorded reading; a new scenario states the check.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: `Dependency updates follow release age and kind` gains the recorded reading and the offline
  check that fails while it is absent, stale or inconsistent.

## Impact

One tracked module, its tests, two Mise tasks, one reading file, the four moved pins with their locks, and the
requirement that owns the close refresh. The product source does not change; the release runtime moves by one patch
release, which the release path already validates.

- **Authority boundary:** Mise's `minimum_release_age` stays the one declaration of the age, and each pin's own file
  stays its declaration; the reader derives from both and writes nothing but its reading.
- **Non-goals:** turning the network read into a hosted gate (the reading needs PyPI, npm, GitHub and the vendor
  indexes, so the gate is offline and reads the last recorded one); a per-Change reading file inside the Change
  directory, which ETHOS classifies as an uncovered material path; and any change to Renovate's proposal policy,
  which `renovate-node-release-time` owns.
