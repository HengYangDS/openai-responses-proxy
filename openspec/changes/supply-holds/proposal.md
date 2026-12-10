# Proposal

## Why

The close refresh now names every pin whose admitted release has passed the release age, and it has no way to
record a pin the platform cannot run. On 2026-12-10 the runtime moved to Python 3.14.11 and GitLab dev's
`verify-performance-accepted` refused it in 20 seconds with `Session performance aborted: release interpreter
differs from the immutable release runtime`: the CI uv image
(`ghcr.io/astral-sh/uv:0.13.13-python3.14-trixie-slim@sha256:5a81133c…`) ships Python 3.14.10, and
`uv python install --no-bin 3.14.11` inside it answers `No download found for request:
cpython-3.14.11-linux-aarch64-gnu` (both read in this lane). No uv image built on 3.14.11 exists at this uv
version, and 0.13.14 does not exist. The move the reading found cannot run anywhere the repository's release jobs
run, and the repository had no way to say so: the reading would either record a move it cannot apply or hide it.

## What Changes

- `.config/checks/supply/policy.toml` declares a hold: one declared pin and the reason the platform cannot run its
  admitted release.
- The reader applies each hold to its row — no move, held, the reason recorded on the row — and reports a hold that
  names no declared pin, or carries no reason, as a gap, so the list cannot rot silently.
- Python returns to 3.14.10 at `[tools]`, `mise.lock` and the release image, with the hold naming why; the reading is
  rewritten with no due move.
- `release-governance`'s `Dependency updates follow release age and kind` gains the hold, and its close scenario
  gains the declaration.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: `Dependency updates follow release age and kind` gains a declared hold for a pin whose
  admitted release the platform cannot run.

## Impact

One policy file, the reader and its tests, the Python pin with its lock and image digest, the reading, and the
requirement that owns the close refresh. The product source does not change apart from the runtime returning to the
patch it ran before.

- **Authority boundary:** the hold is declaration, not evidence: it names a pin and a reason, and the reader still
  reads the registry. Removing a hold is what lets the pin move again; the reader cannot remove it.
- **Non-goals:** holding a pin whose platform *can* run the release (the hold is refused when the pin is unknown, and
  the reading still shows a held row, so a stale hold is visible), and any change to the release age or to the
  proposal policy.
