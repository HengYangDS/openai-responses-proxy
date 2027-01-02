# Tasks

## 1. Pin

- [x] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.3 to
      0.3.0-beta.4 and regenerate `.config/mise/mise.lock`; done when the lock holds 0.3.0-beta.4
      for the declared platforms. (2027-01-02: the lock's ETHOS block carries 0.3.0-beta.4 for
      the five declared platforms with the checksums and asset URLs that native `mise lock`
      produced in the filmkit and toolchain-management checkouts; `mise install --locked`
      resolves 0.3.0-beta.4 and reports all tools installed.)
- [x] 1.2 Rebind the repository runtime to 0.3.0-beta.4 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.4 with no required gap.
      (2027-01-02: `ethos hook install --runtime <host-store 0.3.0-beta.4 runtime> --reason …`
      reported `pass installed`; `ethos status --json` reports runtime 0.3.0-beta.4 with no
      required gap.)
- [x] 1.3 Record the move under `Unreleased` in `CHANGELOG.md`; done when the Lane format check
      passes. (2027-01-02: the `[Unreleased]` `Changed` section carries the pin move.)

## 2. Verification

- [ ] 2.1 Check the repository on 0.3.0-beta.4; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes.
- [ ] 2.2 Full proof and landing; done when the full proof passes on the lane head and the Change
      lands on `dev`.
