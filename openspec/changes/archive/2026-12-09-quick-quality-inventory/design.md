# Design

## Context

`noxfile.quick` runs `python_quality.static` and then pytest over three
hand-listed paths. `tools/quality/python.behavior` runs the full inventory
under the marker expression `not native_distribution and not native_observer
and not repository_toolchain`, held as a literal inside `behavior()`; nothing
else names it. See `proposal.md` for why the mismatch matters.

The selection is where the two disagree: `tests/quality` holds 36 test modules
and the three paths cover a small part of them. On the day the proposal
describes, the proof's `python-matrix` was the first reader of a new subprocess
call, which is the expensive place to learn it.

## Goals / Non-Goals

**Goals**

- The editing loop selects every deterministic quality check in the directory,
  so a new one is covered without a second edit.
- The toolchain-bound tests stay out of the loop through the same declared
  markers the full inventory uses.
- One module owns the marker expression.

**Non-Goals**

- No threshold on how long the loop may take; that is a decision for a Change
  that would need it, with its own measurement.
- No change to the marker vocabulary or to what the full proof runs.

## Decisions

### D1: The quick loop covers the directory, not a list

`quick` names `tests/quality` and the shared marker expression. A test added to
the directory is in the loop without a second edit, so the loop cannot fall
behind the directory the way a hand list does. Rejected: appending
`test_subprocess_text.py` and `text_layout.py` to the list. That keeps the same
defect at a smaller scale and would need the same edit again.

### D2: One owner for the marker expression

The expression moves to `tools/quality/python.py` as the module constant
`PORTABLE_MARKERS`, which both `behavior()` and `quick` pass. Two literals
would be two authorities for which tests are toolchain-bound; one constant
cannot disagree with itself.

### D3: Cost is measured, not assumed

Both selections were run on this host at nice 15 with the same environment and
interleaved under the same load: 167 tests took 41/45/49 s for the three paths
and 584 tests took 77/55/67 s for the directory, 26 deselected. A first pass on
an idle host gave 27.6 s and 34.0 s. The added 417 tests cost about 22 s under
load and 6 s quiet, and `mise run quick` end to end now takes 78-108 s instead
of about 40 s: the loop roughly doubles, and stays inside two minutes.

### D4: What stays with the full proof

The 26 deselected tests need the native distribution, the native observer or
the repository toolchain; `quick` must run without them, and the full proof's
`python-matrix` still runs them. The Change keeps that split as it is.

## Risks / Trade-offs

- **The directory grows, and `quick` grows with it** (already from about 40 s to
  78-108 s) → the loop stays inside two minutes today; a test that would push
  it further is decided by the Change that adds it, with a measurement.
- **A test in the directory that needs something the loop lacks fails the
  loop** → that is the intended direction: the loop refuses rather than skips,
  and the markers are the declared way to say a test needs a toolchain.

## Migration Plan

One line of `noxfile.py`, one constant in `tools/quality/python.py`, two test
assertions and one Changelog bullet, landed and archived with this Change.
Rollback: revert them, which restores the three-path selection; no data,
projection or client state is involved.

## Open Questions

None.
