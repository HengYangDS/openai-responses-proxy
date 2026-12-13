# Tasks

## 1. Move ETHOS

- [ ] 1.1 Install and select 0.2.0-beta.15, write the pin and lock it (D1, D2).
      Done when `.config/mise/config.toml`'s pin line names 0.2.0-beta.15 and
      nothing else changed in it, `mise.lock` changed only in ETHOS's entries
      with checksums equal to the GitHub asset digests, and `ethos status` in
      the lane reports runtime 0.2.0-beta.15.
- [ ] 1.2 Carry the paradigm's opening paragraph in `AGENTS.md`, if beta.15's
      `repair-paradigm --pin` reports that obligation. Done when a second run
      reports no `report_only` entry; the report under beta.14 already read
      `conforming`, so the tick may say "none reported".
- [ ] 1.3 State the release command without `--tag` in
      `docs/operations/forge-operations.md`, and refuse a `--tag` mention beside
      `ethos land --release` in `tools/release/metadata.py` (D3). Done when the
      document's release step passes no `--tag`, the reader's refusal is covered
      by `tests/quality/repository/test_publication.py`, and that file passes.
- [ ] 1.4 Confirm that no tracked reader of the three removed fields exists
      (D4). Done when `git grep` over the tracked tree returns no reader, and
      the result is stated in this task.

## 2. Supply and record

- [ ] 2.1 Re-record the supply reading and apply every move it names, as the
      release age admits them. Done when `mise run supply:write` reports no
      unapplied move, `mise run check`'s supply gate passes on the formatted
      reading, and each move is named in this task.
- [ ] 2.2 Record the Change in `## [Unreleased]` of `CHANGELOG.md`. Done when it
      names the pin move, the operations document and the check, and every
      release still younger than the age.

## 3. Verify

- [ ] 3.1 Run the repository's governance and specification gates on the final
      planning head. Done when `.venv/bin/python -m tools.quality.governance`,
      `ruff` and `openspec validate --all --strict` each exit 0 and the receipts
      are named here.
- [ ] 3.2 Read one independent review of the whole Change by a fresh session
      that has not seen it, and answer it. Done when every finding is answered
      in code or in `design.md`.
- [ ] 3.3 Run `mise run check` and the ETHOS full proof of the archived head,
      each under its own host ticket. Done when both exit 0 and this task names
      the heads and the attestation.
