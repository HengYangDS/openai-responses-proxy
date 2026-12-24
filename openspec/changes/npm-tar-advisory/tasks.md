# Tasks

## 1. Apply the override

- [ ] 1.1 Override `skills` to 1.12.2 in `package.json` and resolve
      `package-lock.json` with the selected npm, scripts ignored (D1, D2). Done
      when the lock resolves `skills` 1.12.2 and `tar` 8.1.12, no `tar` below
      8.0.2 remains, no other package version changes, and `npm audit --json`
      reports zero vulnerabilities.
- [ ] 1.2 Accept the lock with `mise run bootstrap`: `npm ci --ignore-scripts`
      and `npm audit signatures` pass, and `openspec validate --all --strict`
      and `openspec list` run from the lane's installed tree. Done when each
      exits zero.
- [ ] 1.3 Record the change under `## [Unreleased]` in `CHANGELOG.md`, and
      state that `mise run supply` reports no move due. Done when governance and
      the prose gate pass.

## 2. Verify

- [ ] 2.1 Run `openspec validate --all --strict`, governance, `mise run quick`
      and `mise run supply`. Done when each exits zero.
- [ ] 2.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer every finding in code or in
      `design.md`. Done when every finding is answered.
- [ ] 2.3 Pass the ETHOS full proof under a host ticket. Done when the proof of
      the lane head passes.
