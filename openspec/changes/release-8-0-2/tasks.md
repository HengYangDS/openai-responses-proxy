## 1. Release record

- [x] 1.1 Set `VERSION` to `8.0.2` and move the two Unreleased entries to
      `## [8.0.2] - 2026-12-03` (D1). Done when
      `tools.release.metadata --prepare-release` reports 8.0.2 OK. Done in
      `49815121`; after tagging, `--tag v8.0.2` reports 8.0.2 OK.

## 2. Verification

- [x] 2.1 Pass the ETHOS full proof under a host ticket. Done when the proof of
      the lane head passes. It passed on `29d2e1fd` with ten gates, attestation
      `f0e2c070`.

## 3. Publication procedure

- [ ] 3.1 `docs/operations/forge-operations.md` states that publication is
      complete only when `verify` reports `VERIFIED`, and which credential
      GitHub publication, GitLab publication and `verify` each read (D3).
      Done when the pre-queue checks pass on the lane head.
- [ ] 3.2 One fresh independent review of section 3 is answered in the
      document or the design.
