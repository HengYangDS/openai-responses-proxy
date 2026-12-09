# Proposal

## Why

`quick` is the editing feedback loop, and it runs three hand-listed paths of
`tests/quality`. The directory's other deterministic checks — the subprocess
text rule among them — run only in the full proof's `python-matrix`. A test
written on 2026-12-10 passed both `quick` and `nox -s release` and then failed
the proof on a text-mode `Popen` without `encoding=`; because the Change was
already archived, the one-line fix cost a compensation, a re-archive and a
second proof, about 75 minutes. The hand list is what kept the cheap check
invisible, and the next new source file meets the same gap.

## What Changes

- `noxfile.py`, `quick`: run `tests/quality` as one directory under the marker
  expression the full inventory already uses, instead of three hand-listed
  paths. Membership belongs to the directory, so a new quality check is
  covered the day it lands.
- `tools/quality/python.py`: the marker expression becomes one module constant
  that `behavior()` and `quick` both use, so the two cannot drift.
- `tests/quality/orchestration/test_sessions.py`: the `quick` assertion names
  the directory and the shared constant.
- `CHANGELOG.md`: one `### Fixed` bullet.

Measured on this host at nice 15, interleaved three times under the same load:
the three paths ran 41/45/49 s and the whole directory 77/55/67 s (medians 45 s
and 67 s), 167 tests against 584 with 26 toolchain-marked tests deselected. A
first pass on an idle host gave 27.6 s and 34.0 s. `mise run quick` end to end
now takes 78-108 s of wall time, about twice the old loop's 40 s.

No product code, endpoint, workflow, release asset or client-facing behaviour
changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `.openspec.yaml` sets `skip_specs`; the
`ci-diagnostics` requirement that mentions `quick` governs the diagnostic
report's shape, not which tests the loop selects.

## Impact

`noxfile.py`'s `quick` session, one constant in `tools/quality/python.py`, one
assertion in `tests/quality/orchestration/test_sessions.py` and one Changelog
bullet. A local proof covers them; hosted CI, publication, installation and
runtime acceptance are untouched, and this Change claims no result on any of
them. Out of scope: the marker vocabulary, the full proof's gate list, and how
long `quick` should stay cheap — a future check that slows it down is a
decision for the Change that adds it.
