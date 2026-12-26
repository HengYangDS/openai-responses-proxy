# Design

## Context

ETHOS 0.3.0-beta.1 is the first 0.3.0 pre-release; `v0.3.0-beta.1` is an annotated tag published 2026-12-26
00:12:51Z. The repository pins 0.2.0 and exempts `github:HengYangDS/ethos` from the release age
(`minimum_release_age_excludes`). The recorded supply reading of 2026-12-26T05:55:03Z (docs/evidence/supply-reading.json) reports 0 moves
due and 6 held; the earlier pre-move read of 04:08:29Z (conversation record) admitted the npm lock move and
`nox`.

| Input     | Now        | Admissible                                                       | Source                     | Ships               |
| --------- | ---------- | ---------------------------------------------------------------- | -------------------------- | ------------------- |
| ETHOS pin | 0.2.0      | 0.3.0-beta.1                                                     | `.config/mise/config.toml` | yes, tooling        |
| nox       | 2026.10.20 | 2026.12.24 (released 2026-12-25T04:33Z)                          | `pyproject.toml [quality]` | development tooling |
| npm lock  | 2 entries  | `tar` 8.2.1, `chardet` 2.2.2 by `npm update --package-lock-only` | `package-lock.json`        | development tooling |

## Goals / Non-Goals

**Goals:** move the pin and lock to 0.3.0-beta.1, take the shared design rule, rebind the runtime, and record
the close supply refresh.

**Non-Goals:** any product behavior; the six host-managed supply pins; anything the reader does not admit.

## Decisions

### D1. Move only the pin and the lock

`mise lock --upgrade` regenerates `.config/mise/mise.lock` from the moved pin (lockfile version 5, pruning
0.2.0); the release's `SHA256SUMS` is the checksum the lock must carry. `mise lock --check --json` and
`mise install --locked` prove the lock.

### D2. Take the shared design rule through the paradigm repair

`ethos lane repair-paradigm --apply` writes the rule into `openspec/config.yaml`; the report must show no
required gap.

### D3. Rebind the runtime with the native hook installer

`ethos hook install --runtime <0.3.0-beta.1 runtime> --reason ...` selects the new runtime and writes the
successor receipt; `ethos status --json` reads 0.3.0-beta.1.

### D4. The close refresh takes the nox and npm lock moves

`nox` moves to 2026.12.24 in `pyproject.toml [quality]` with uv's lock refreshed; `npm update --package-lock-only`
under the declared age takes the npm lock move; `mise run supply:write` records the reading.

`nox` 2026.12.24 builds `create_tmp` from `runner.start_dir`; the mocked runner in
`tests/quality/orchestration/conftest.py` sets that to `tmp_path` (the native runner's is the Noxfile directory;
the fixture's `envdir` is absolute, so the resolved path is unchanged).

## Risks / Trade-offs

- [a pre-release ETHOS breaks a repository check] -> the full proof runs on the moved pin; rollback is reverting
  the pin and the lock.
- [the runtime rebind points at a different install] -> the receipt records the selected digest and the old
  runtime remains installed for rollback.

## Review

One independent review of the whole Change, by a fresh session that had not seen it, answered with two
Important findings and six Minor, each answered:

1. The design named "seven host-managed supply pins"; the policy holds six, and `nox` moved. Corrected to six.
2. The proposal's Impact omitted `pyproject.toml`, `uv.lock` and `tests/quality/orchestration/conftest.py`;
   added.
3. The CHANGELOG close-refresh entry omitted `nox`; added.
4. The Context cited the pre-move read of 04:08:29Z; it now cites the recorded reading of 05:55:03Z beside the
   pre-move read as the conversation record.
5. "as the native runner does" was inaccurate; the design now says the native `start_dir` is the Noxfile
   directory and the fixture's absolute `envdir` leaves the path unchanged.
6. `mise lock` and `mise lock --upgrade` were used for the same action; both docs now say `mise lock --upgrade`.
7. Task 1.1 now records that the pin was moved by edit and `ethos lane repair-paradigm --pin --apply` reports
   conforming.
8. The reading's ETHOS row shows `current` 0.3.0-beta.1 with `admitted` 0.2.0; the reader orders a pre-release
   pin above the stable release for an exempt pin, as designed, not a defect.

Checked and correct: `mise.lock` moves only ETHOS (5 platforms, checksums and URLs at v0.3.0-beta.1, version
2 -> 5); `package-lock.json` moves only `tar` and `chardet`; `uv.lock` moves only `nox`; the reading reports 0
moves due and 6 held; `openspec/config.yaml` gains exactly the line 0.3.0-beta.1 adds; the fixture change is
the minimal fix.
