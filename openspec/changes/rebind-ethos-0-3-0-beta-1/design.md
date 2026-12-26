# Design

## Context

ETHOS 0.3.0-beta.1 is the first 0.3.0 pre-release; `v0.3.0-beta.1` is an annotated tag published 2026-12-26
00:12:51Z. The repository pins 0.2.0 and exempts `github:HengYangDS/ethos` from the release age
(`minimum_release_age_excludes`). The supply reader at 2026-12-26T04:08:29Z admits one npm lock move (2 lock
entries) and holds the rest.

| Input     | Now        | Admissible                                                       | Source                     | Ships               |
| --------- | ---------- | ---------------------------------------------------------------- | -------------------------- | ------------------- |
| ETHOS pin | 0.2.0      | 0.3.0-beta.1                                                     | `.config/mise/config.toml` | yes, tooling        |
| nox       | 2026.10.20 | 2026.12.24 (released 2026-12-25T04:33Z)                          | `pyproject.toml [quality]` | development tooling |
| npm lock  | 2 entries  | `tar` 8.2.1, `chardet` 2.2.2 by `npm update --package-lock-only` | `package-lock.json`        | development tooling |

## Goals / Non-Goals

**Goals:** move the pin and lock to 0.3.0-beta.1, take the shared design rule, rebind the runtime, and record
the close supply refresh.

**Non-Goals:** any product behavior; the seven host-managed supply pins; anything the reader does not admit.

## Decisions

### D1. Move only the pin and the lock

`mise lock` regenerates `.config/mise/mise.lock` from the moved pin; the release's `SHA256SUMS` is the checksum
the lock must carry. `mise lock --check --json` and `mise install --locked` prove the lock.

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
`tests/quality/orchestration/conftest.py` sets that to `tmp_path`, as the native runner does.

## Risks / Trade-offs

- [a pre-release ETHOS breaks a repository check] -> the full proof runs on the moved pin; rollback is reverting
  the pin and the lock.
- [the runtime rebind points at a different install] -> the receipt records the selected digest and the old
  runtime remains installed for rollback.

## Review

One independent review of the whole Change, by a fresh session that had not seen it, is taken before archiving;
its findings and answers are recorded here.
