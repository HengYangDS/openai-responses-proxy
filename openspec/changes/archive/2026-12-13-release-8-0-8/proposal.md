# Proposal

## Why

53 commits wait on `dev` since 8.0.7 (tag `v8.0.7` at `04985d3d`), 64 files and +2239/−117, read at `ce2d0fac`. Besides 8.0.7's own
archive they carry six archived Changes: `stalled-tls-expiry-assertion`, `ethos-prerequisites-when-missing`,
`wall-clock-liveness-bounds`, `test-liveness-bound`, `ethos-beta-15-supply` and `correct-ethos-beta-15-record`. No
file under `src/` changed, so this release ships tests, CI, tooling and documentation rather than new proxy
behaviour; the installed payload moves only by two runtime dependencies and `VERSION`, so the standing supply
policy's close refresh and the release record are the substance of this Change.

## What Changes

- `VERSION` becomes 8.0.8, and `## [8.0.8] - 2026-12-13` records what the six Changes changed: the ETHOS pin moves
  to 0.2.0-beta.15 with the operations reader refusing the removed `--tag`; CI proves the native architecture and
  refuses to run without the prerequisites; timing assertions are bounded by one liveness constant; and the landed
  beta.15 record is corrected where it named the wrong driver.
- The reading at the release head names two moves, and this release takes both: `uv` 0.13.14 to 0.13.15 and the
  Renovate image 45.30.2 to 45.30.3, with 45.30.4 taken when it crossed the age before the reading was written.
  Both are tooling-only. The recorded reading keeps filelock 4.5.3, OpenSpec 2.4.1 and Renovate 45.32.2 as older
  than the age, and mise 2026.12.7 waits because the GitLab runner runs 2026.12.5.
- `cyclopts` 5.7.5 and `filelock` 4.5.1, moved by the close supply refreshes inside the range, are what the payload
  carries beyond 8.0.7's.
- The predecessor fixture's admission runs locally against the published 8.0.7 asset before the proof.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`; the behaviour this release carries is stated by the Changes it
records, above.

## Impact

The payload is 8.0.7's plus `cyclopts` 5.7.5 and `filelock` 4.5.1 (5.7.4 and 4.5.0 at 8.0.7), so the native asset
differs from 8.0.7's in `VERSION` and those two packages; neither changes the proxy's interface. `uv` and the
Renovate image are tooling-only and do not ship; `requires-python` stays `>=3.14,<3.15`.
