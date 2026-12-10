# Tasks

## 1. macOS through the release path

- [ ] 1.1 Build the release asset twice with `nox -s release`, once from the lane root and once from a second worktree
  of the same commit, into two output directories. Done when both runs accept and each leaves an archive, a manifest
  and its checksum entries.
- [ ] 1.2 Compare the two outputs: the archive's SHA-256, the manifest bytes, the checksum entries and the payload
  modes. Done when every compared file is identical or the differences are named.

## 2. Linux through the pinned image

- [ ] 2.1 Run the same build twice inside the pinned `linux-release-image` digest, mounted at two distinct container
  paths, into two output directories. Done when both runs accept and each leaves its asset set.
- [ ] 2.2 Compare as in 1.2. Done when every compared file is identical or the differences are named.

## 3. Record

- [ ] 3.1 Record the readings, the exact image digest, the commands and the limits in this Change's design and tasks,
  then archive the Change. Done when the readings are written and `ethos lane archive-change` reports
  `proof_not_proven` as its own next step.
