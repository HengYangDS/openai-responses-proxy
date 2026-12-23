# Tasks

## 1. Exempt ETHOS

- [ ] 1.1 Declare the exemption in `.config/mise/config.toml` and make the supply
      reading follow it (D1). Done when tests show an exempt pin admitted at
      publication, every other pin held for the age, and the declared list equal
      to its accepted set.
- [ ] 1.2 Order a pre-release pin below its stable release (D2). Done when a test
      that fails on the old code passes.
- [ ] 1.3 State the exemption in the release policy and the `release-governance`
      delta. Done when `openspec validate --all --strict` passes.

## 2. Move ETHOS

- [ ] 2.1 Select the 0.2.0 runtime, write the pin and lock it (D3). Done when the
      lock changed only in ETHOS's entries with checksums equal to the GitHub
      asset digests, and `ethos status` in the lane reports 0.2.0.
- [ ] 2.2 Read what 0.2.0 requires of this tree (D4). Done when
      `ethos status --json` reports no required gap and every reported gap is
      named here or answered.

## 3. Record and verify

- [ ] 3.1 Record the supply reading and apply every move it names. Done when
      `mise run supply:write` reports no unapplied move.
- [ ] 3.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move, the exemption and the ordering fix.
- [ ] 3.3 Run governance, ruff, `openspec validate --all --strict` and the
      targeted tests on the final planning head. Done when each exits 0.
- [ ] 3.4 Read one independent review of the whole Change by a fresh session and
      answer it. Done when every finding is answered in code or in `design.md`.

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
