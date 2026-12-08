# Tasks

## 1. Move ETHOS

- [ ] 1.1 Select 0.2.0-beta.14 with its `ethos hook install --runtime`, write
      the pin with `ethos lane repair-paradigm --pin` and lock it with
      `mise lock github:HengYangDS/ethos` (D1). Done when the pin line changed
      alone, the lock changed only in ETHOS's entries, and `ethos status` in
      the lane reports runtime 0.2.0-beta.14.
- [ ] 1.2 Carry the paradigm's `agents-entry` paragraph in the opening of
      `AGENTS.md` (D2).
      Done when `ethos lane repair-paradigm --pin` reports no `report_only`
      entry.

## 2. Close refresh

- [ ] 2.1 Move `vars.renovate_image` to
      `ghcr.io/renovatebot/renovate:45.20.1@sha256:8c90c1ab…` and pull that
      digest (D3). Done when `mise run dependencies:check` and
      `mise run dependencies:inspect` pass with it.
- [ ] 2.2 Refresh uv's and npm's locks with the policy's commands and read
      their diffs (D3). Done when each move is named in `CHANGELOG.md`, or the
      lock did not change.
- [ ] 2.3 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when
      it names each move and the releases still younger than the age.

## 3. Verification

- [ ] 3.1 Run `mise run quick`, the governance session and
      `openspec validate --all --strict`. Done when each exits zero on the
      lane's last head that changes more than `tasks.md`; the full proof of
      the archived head covers the ticks after it.
- [ ] 3.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer.
- [ ] 3.3 Re-read the supply immediately before the archive, and apply any
      move it admits first, with its lock and Changelog line, rerunning 3.1.
      Done when the reading reports no admissible move.
