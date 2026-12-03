## 1. Hosted evidence before publication

- [x] 1.1 Write failing tests: GitHub publication refuses before it reads or creates a Release when the tag run is
      missing, running or has an unsuccessful required job; GitLab publication refuses before any Release or package
      request when its tag pipeline, a required job or the GitLab tag does not match the commit; both observers keep
      their verdicts.
- [x] 1.2 Give each observer one check of the tag's CI records, used by its `normalize` and by its Forge's publisher;
      GitLab publication and the `gitlab` command take the release commit; the tests of 1.1 pass.

## 2. Bundle acquisition

- [x] 2.1 Write failing tests: `bundle` places the verified bundle of the exact successful tag run in a new
      directory; it leaves no directory when the run has not passed, the download fails or verification fails; an
      existing output path fails unchanged.
- [x] 2.2 Add `bundle` to the publication command tree; the tests of 2.1 pass.

## 3. Documentation and verification

- [x] 3.1 Forge operations states the maintainer sequence from a published tag to an installed release, with the
      seven-day artifact window and the GitLab credential's handling.
- [x] 3.2 `CHANGELOG.md` records the change under Unreleased.
- [x] 3.3 The pre-queue checks pass, one fresh independent review is answered, and the full ETHOS proof passes on the
      lane head. All on `d533ad94`: the pre-queue checks passed, the review was answered, and the proof passed with
      ten gates, attestation `0d2d9ea2`.
