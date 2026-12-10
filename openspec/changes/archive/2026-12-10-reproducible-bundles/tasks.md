# Tasks

## 1. macOS through the release path

- [x] 1.1 Build the release asset twice with `nox -s release`, once from the lane root and once from a second checkout
      of the same commit, into two output directories. Done when both runs accept and each leaves an archive, a
      manifest and its checksum entries: both runs at `3394b013` accepted 78 tests with one skip and packed the three
      files.
- [x] 1.2 Compare the two outputs: the archive's SHA-256, the manifest bytes, the checksum entries and the payload
      modes. Done when every compared file is identical or the differences are named: all three files are
      byte-identical, and both archives hold 19 entries with the same modes (design, Readings).

## 2. Linux through the pinned image

- [x] 2.1 Run the same build twice inside the pinned `linux-release-image` index, on its `linux/amd64` manifest,
      from two distinct container paths into two output directories. Done when both runs accept and each leaves its
      asset set: both `nox -s release_asset` runs accepted and packed the three files.
- [x] 2.2 Compare as in 1.2. Done when every compared file is identical or the differences are named: all three
      files are byte-identical, and both archives hold 81 entries with the same modes (design, Readings).

## 3. Record

- [x] 3.1 Record the readings, the exact image digests, the commands and the limits in this Change's design and
      tasks, then archive the Change. Done when the readings are written and `ethos lane archive-change` reports
      `proof_not_proven` as its own next step.
