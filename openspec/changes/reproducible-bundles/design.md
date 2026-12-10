# Design

## Context

The repository builds each platform's native release asset from one locked candidate: `nox -s release_asset` builds
the wheel from the session's temporary work, installs it, normalizes packages, freezes with PyInstaller, verifies
black-box behaviour, and packs a manifest-bound archive into the output directory. The macOS job runs
`nox -s release` and the Linux job runs `nox -s release_asset` inside the pinned `linux-release-image` digest, from a
canonical release source root that the job materializes for that purpose.

Two requirements already demand byte identity from that path. `ci-diagnostics` requires byte-identical archives,
manifests and checksum entries from every platform that both Forge planes build; `runtime-upgrade` requires identical
digests from independent Linux builds. The artifact layer is already tested for it
(`tests/release/artifact/test_bundle.py` builds two bundles from distinct checkout roots and compares them), and the
macOS candidate was proven once by task 10.2's own run. Nothing has compared two native builds on Linux, or run the
comparison through the release sessions at all.

## Goals / Non-Goals

**Goals:**

- One recorded reading per platform that says whether two native release builds of one commit, from two distinct
  checkout roots, produce the same archive bytes, manifest, checksum entries and payload modes.
- The proof runs through the sessions that the release uses, so it measures the path publication relies on.
- Any difference is found and named before publication, not after.

**Non-Goals:**

- A new gate, session or workflow step. The proof is a reading, not a declaration; turning it into a hosted
  comparison would double every release build's cost for a property the artifact tests already guard.
- The assembled release's signature and trust anchors, and the cross-Forge comparison of published assets: publication
  and task 10.5 own those.
- Other platforms, architectures, or toolchains.

## Decisions

**D1: The proof uses the release sessions, not the candidate session.**

Task 10.2's remaining gap is "formal release evidence", and the earlier macOS reading came from the candidate path.
`nox -s release` on macOS and `nox -s release_asset` on Linux are exactly what the release jobs run, so a reading from
them covers the packaging and acceptance steps that the candidate path does not run.

**D2: Two distinct checkout roots at one commit, not two builds in one root.**

The `ci-diagnostics` scenario names "different checkout paths or installer timestamps" as the divergence to survive.
A second root at the same commit exercises the checkout path, the wheel's install paths and any absolute path that a
build records, in one run. The second root is a Git worktree of the same commit with its own environment, so the two
builds share no file.

**D3: Compare the four bytes that the requirement names, and state the signature's stage.**

The comparison is exact on the archive, the manifest, the checksum entries and the payload modes, because those are
what the requirement names and what an installer reads. A signature is not compared as a byte sequence: the
per-platform asset is packed unsigned and the assembled release is the signed object, so the reading states which
stage carries a signature rather than implying the asset is signed.

**D4: Linux runs the same commands inside the pinned digest, from two paths inside the container.**

The Linux job's steps are plain `uv` and `nox` commands with the image's own Python, so the proof mirrors them with
the repository mounted at two distinct container paths. The image digest is the one that
`.config/ci/graph/toolchains.cue` declares; a different digest would prove a different toolchain.

## Risks / Trade-offs

- **Cost.** Four native builds in total, two per platform, each several minutes. They run once, in this Change's
  lane; nothing repeats them.
- **The container is not the CI runner.** The hosted Linux job runs the same commands in the same image, but with the
  runner's cache and network settings. A reading here proves the toolchain and the source, not the runner; the hosted
  jobs remain the publication-time evidence.
- **PyInstaller can be nondeterministic.** If a platform differs, the difference is the finding, and the Change
  carries the repair and a second measurement instead of a paragraph explaining away the bytes.
- **Modes differ across platforms.** The reading compares modes within a platform, not between them, because the two
  platforms' file modes are not expected to match each other.

### Readings

All four builds ran at commit `3394b013` of this lane, each under a host-admission ticket, with the raw logs and the
comparison files kept in the ignored `build/` directory.

| Platform     | Session                | File                                                | Bytes    | SHA-256 of both builds |
| ------------ | ---------------------- | --------------------------------------------------- | -------- | ---------------------- |
| macos-arm64  | `nox -s release`       | `openai-responses-proxy-8.0.5-macos-arm64.tar.gz`   | 16722940 | `984fa473…bcb0e9`      |
| macos-arm64  | `nox -s release`       | `openai-responses-proxy-macos-arm64.manifest.json`  | 2249     | `4a4ecd04…852e05`      |
| macos-arm64  | `nox -s release`       | `SHA256SUMS`                                        | 229      | `1d937bb9…cbf5fa`      |
| linux-x86_64 | `nox -s release_asset` | `openai-responses-proxy-8.0.5-linux-x86_64.tar.gz`  | 32644319 | `23fd6225…23787e`      |
| linux-x86_64 | `nox -s release_asset` | `openai-responses-proxy-linux-x86_64.manifest.json` | 10804    | `f262bce0…513059`      |
| linux-x86_64 | `nox -s release_asset` | `SHA256SUMS`                                        | 231      | `bf2930b0…ccf49a`      |

- **macOS.** The two roots were this lane's worktree and a separate clone of the same commit under `/private/tmp`.
  Each run accepted 78 tests with one skip, the Linux user-service boundary, and packed three files; every file of
  the two outputs is byte-identical. The archive holds 19 entries, 18 at mode 0644 and the executable at 0755, in
  both.
- **Linux.** The two roots were `/workspace-a` and `/workspace-b`, two clones of the same commit inside one container
  of the pinned index's `linux/amd64` manifest (`sha256:55597a36…`), with uv 0.13.13 and the repository's
  `UV_CONFIG_FILE`, as the CI job sets it. Every file of the two outputs is byte-identical; the archive holds 81
  entries, 80 at mode 0644 and the executable at 0755, in both.
- **Signature.** Neither platform asset carries a signature: `pack` writes the archive, its manifest and
  `SHA256SUMS`, and the assembled release is the object that publication signs. The readings say nothing about that
  signature, which task 10.5 verified against its trust anchors.

The Linux reading has two limits. The host is arm64, so the container ran x86_64 under emulation; the bytes are
those the pinned toolchain produces, but the run is not the hosted runner. And the first two Linux attempts failed
before any comparison: one without `UV_CONFIG_FILE`, where uv refused the lock for a missing release age, and one
on the index's default arm64 manifest, where `pack` refused `Linux-aarch64` as an unsupported release platform. Both
were setup errors of the proof, not of the build, and are kept in the logs.

## Migration Plan

No migration. Nothing deployed, pinned or released changes.

## Open Questions

None.
