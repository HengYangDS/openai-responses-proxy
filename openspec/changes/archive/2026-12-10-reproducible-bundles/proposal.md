# Proposal

## Why

Task 10.2 of the archived `terminal-product-convergence` left two pieces open: "Linux and formal release evidence
remain open", while the macOS candidate was already proven (`test-ownership-20261019/native-macos-reproducibility.json`:
46 black-box and six native lifecycle cases, and independent builds with identical archive, manifest and checksum
bytes). Two requirements already state the outcome this task proves: `ci-diagnostics` "Native release payloads are
reproducible" requires byte-identical archives, manifests and checksum entries on every platform that both Forge
planes build, and `runtime-upgrade` "Native release artifacts are reproducible" requires identical SHA-256 digests
from independent Linux builds.

What has never been recorded is one native bundle built twice on Linux, and the release path itself building the
same commit twice from distinct checkout roots — macOS through `nox -s release`, Linux through `nox -s release_asset`
in the pinned release image.

## What Changes

- Build the platform's release asset twice from two distinct checkout roots at this Change's head: on macOS through
  `nox -s release`, and on Linux through `nox -s release_asset` inside the pinned `linux-release-image` digest.
- Compare the two outputs: the archive bytes, the manifest, the checksum entries and the payload modes, and read
  whether the platform asset carries a signature at this stage or only the assembled release does.
- Record the readings in this Change's design and tasks. If a platform differs, this Change carries the fix and a
  second measurement before it closes.

No product code, gate, workflow, budget or released asset changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Both requirements already state byte identity; `.openspec.yaml` sets `skip_specs`, and this Change proves them
rather than restating them.

## Impact

The Change's own record carries the method and the readings; raw build output stays in the ignored `build/`
directory until the Change closes. Out of scope: publishing any release, re-signing, other platforms, other
architectures, and turning the double build into a hosted gate.

- **Authority boundary:** the release path's own sessions and the pinned image digest are used unchanged; the proof
  adds no build step, and it changes no declaration that those sessions read.
- **Non-goals:** the assembled-release signature and its trust anchors, which publication owns; the cross-Forge
  comparison of published common assets, which task 10.5 proved; and the SBOM and provenance outputs that left with
  task 8.7.
