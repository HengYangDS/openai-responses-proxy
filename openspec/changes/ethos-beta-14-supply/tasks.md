# Tasks

## 1. Move ETHOS

- [x] 1.1 Select 0.2.0-beta.14 with its `ethos hook install --runtime`, write
      the pin with `ethos lane repair-paradigm --pin` and lock it with
      `mise lock github:HengYangDS/ethos` (D1). Done when the pin line changed
      alone, the lock changed only in ETHOS's entries, and `ethos status` in
      the lane reports runtime 0.2.0-beta.14. In `31817f0d` the pin line
      changed alone and the lock changed only in ETHOS's entries, whose
      checksums equal GitHub's asset digests; `ethos status` reports
      0.2.0-beta.14.
- [x] 1.2 Carry the paradigm's `agents-entry` paragraph in the opening of
      `AGENTS.md` (D2). Done when `ethos lane repair-paradigm --pin` reports no
      `report_only` entry. It reports `conforming` with none after `31817f0d`.

## 2. Close refresh

- [x] 2.1 Move `vars.renovate_image` to
      `ghcr.io/renovatebot/renovate:45.20.1@sha256:8c90c1ab…` and pull that
      digest (D3). Done when `mise run dependencies:check` and
      `mise run dependencies:inspect` pass with it. Both pass on `0759b795`;
      the inventory extracted the `mise`, `npm`, `pep621` and `regex` managers.
- [x] 2.2 Refresh uv's and npm's locks with the policy's commands and read
      their diffs (D3). Done when each move is named in `CHANGELOG.md`, or the
      lock did not change. Neither lock changed.
- [x] 2.3 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when
      it names each move and the releases still younger than the age. It does
      on `217e84ef`.

## 3. Verification

- [x] 3.1 Run `mise run quick`, the governance session and
      `openspec validate --all --strict`. Done when each exits zero on the
      lane's last head that changes more than `tasks.md`; the full proof of
      the archived head covers the ticks after it. Each exits zero on
      `217e84ef`.
- [x] 3.2 Answer one fresh independent review of the whole Change in code or
      design. Done when every finding has an answer. Reviewed on 2026-12-09 at
      `0759b795`: approve with changes, three Important findings (task 3.1's
      condition, the selection's timing, a move that passes the age before the
      archive) and six Minor ones, all answered in `217e84ef`.
- [x] 3.3 Re-read the supply immediately before the archive, and apply any
      move it admits first, with its lock and Changelog line, rerunning 3.1.
      Done when the reading reports no admissible move. The reading at
      2026-12-08T18:10:24Z reports none.
