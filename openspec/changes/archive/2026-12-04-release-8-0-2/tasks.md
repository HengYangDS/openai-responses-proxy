## 1. Release record

- [x] 1.1 Set `VERSION` to `8.0.2` and move the two Unreleased entries to
      `## [8.0.2] - 2026-12-03` (D1). Done when
      `tools.release.metadata --prepare-release` reports 8.0.2 OK. Done in
      `49815121`; after tagging, `--tag v8.0.2` reports 8.0.2 OK.

## 2. Release record verification

- [x] 2.1 Pass the ETHOS full proof under a host ticket. Done when the proof of
      the lane head passes. It passed on `29d2e1fd` with ten gates, attestation
      `f0e2c070`.

## 3. Publication procedure

- [x] 3.1 State in `docs/operations/forge-operations.md` that dual-Forge
      publication is complete only when `verify` exits 0, and which credential
      GitHub publication, GitLab publication and `verify` each read (D3). Done
      when the pre-queue checks pass on the lane head that holds it. They passed
      on `e6a1cb87`.
- [x] 3.2 Have one fresh independent reviewer review the 3.1 commit. Done when
      every finding is answered in the document or the design. A fresh review
      of `a37e10f8` returned six Important and five Minor findings, all
      answered in `e6a1cb87`; the one asking for a proof task in this group is
      answered by D2.
