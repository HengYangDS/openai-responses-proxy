# Tasks

## 1. Exempt ETHOS

- [x] 1.1 Declare the exemption in `.config/mise/config.toml` and make the supply
      reading follow it (D1). Done when tests show an exempt pin admitted at
      publication, every other pin held for the age, and the declared list equal
      to its accepted set.
      `23b69436` adds the list and follows it; both supply tests failed on the old
      code, and the settings test compares the complete list.
- [x] 1.2 Order a pre-release pin below its stable release (D2). Done when a test
      that fails on the old code passes.
      The test raised `ValueError` on `0.2.0-beta.18` before the change and passes
      after it.
- [x] 1.3 State the exemption in the release policy and the `release-governance`
      delta. Done when `openspec validate --all --strict` passes.
      OpenSpec reports 10 passed.

## 2. Move ETHOS

- [x] 2.1 Select the 0.2.0 runtime, write the pin and lock it (D3). Done when the
      lock changed only in ETHOS's entries with checksums equal to the GitHub
      asset digests, and `ethos status` in the lane reports 0.2.0.
      The lock changed only in ETHOS's five platform entries, each checksum equal
      to the GitHub asset digest; `ethos status` reports 0.2.0.
- [x] 2.2 Read what 0.2.0 requires of this tree (D4). Done when
      `ethos status --json` reports no required gap and every reported gap is
      named here or answered.
      Under 0.2.0 `ethos status` reports no required gap and the paradigm reports
      no gap at all.

## 3. Record and verify

- [x] 3.1 Record the supply reading and apply every move it names. Done when
      `mise run supply:write` reports no unapplied move.
      The reading of 2026-12-23T12:02:47Z records 46 rows, no move and ETHOS as the
      exempt pin, admitted at 0.2.0. OpenSpec moved to 2.4.2 with the `skills`
      1.10.1 it requires, and the lock refresh moved `chardet` to 2.2.1; npm names
      the same advisories before and after. Six toolchain pins stay under their
      declared holds.
- [x] 3.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move, the exemption and the ordering fix.
      `55141490` completes the entries.
- [x] 3.3 Run governance, ruff, `openspec validate --all --strict` and the
      targeted tests on the final planning head. Done when each exits 0.
      On `55141490`: governance, ruff check and format and OpenSpec exit 0. The
      quality, forge and CI tests report 811 passed; the two tests marked
      `native_observer` need ETHOS's own gate environment and run in the full
      proof.
- [x] 3.4 Read one independent review of the whole Change by a fresh session and
      answer it. Done when every finding is answered in code or in `design.md`.
      The reviewer read `b6993dc0..7e026637` and found 1 Important (the policy and
      the specification still kept ETHOS's pin outside the refresh) and 6 Minor.
      `feaa7347` answers the Important one, the wording, the test of publication time,
      the recorded exemption and the credit for `chardet`. The other forms Mise
      accepts are answered in D1, and the limit of the version key is stated in
      the code.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
