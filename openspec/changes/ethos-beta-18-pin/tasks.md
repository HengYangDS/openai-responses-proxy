# Tasks

## 1. Move ETHOS

- [ ] 1.1 Install 0.2.0-beta.18, write the pin and lock it (D1, D2).
      Done when `.config/mise/config.toml`'s pin line names 0.2.0-beta.18 and
      nothing else changed in it, `mise.lock` changed only in ETHOS's entries
      with checksums equal to the GitHub asset digests, and `ethos status` in
      the lane reports runtime 0.2.0-beta.18.
- [ ] 1.2 Declare the screen module in `.ethos/profile.toml` (D3).
      Done when `ethos status --json` under beta.18 reports no screen or
      structured-logging gap and no unused `[screen].modules` entry.
- [ ] 1.3 Confirm that no other beta.18 obligation reaches the tree (D4).
      Done when `ethos status --json` reports `required_gaps` and
      `reported_gaps` empty, and the result is stated in this task.

## 2. Record

- [ ] 2.1 Re-record the supply reading and apply every move it names, as the
      release age admits them. Done when `mise run supply:write` reports no
      unapplied move and each move is named in this task.
- [ ] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move and the screen declaration, and every release still
      younger than the age.

## 3. Verify

- [ ] 3.1 Run the repository's governance and specification gates on the final
      planning head. Done when `.venv/bin/python -m tools.quality.governance`,
      `ruff` and `openspec validate --all --strict` each exit 0 and the receipts
      are named here.
- [ ] 3.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding is answered
      in code or in `design.md`.
- [ ] 3.3 Run `mise run check` on the head this record closes, and the ETHOS
      full proof of the archived head, each under its own host ticket. Done
      when the check exits 0 and this task names its head and counts.
