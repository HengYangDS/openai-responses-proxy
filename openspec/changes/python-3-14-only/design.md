# Python 3.14 only

## Context

- `.config/ci/graph/proof.cue` declares the supported minors once, `#RuntimeMatrix.python`, and renders
  `.config/ci/python-versions`, which Nox reads; both Forge workflows read the CUE value. `noxfile.py` takes the
  matrix's first minor as the floor, where `quality` and `coverage` run and ty checks, and its last as the latest,
  where `quick` runs; `full` runs `tests` on every minor after the first.
- GitHub's `python-matrix` job publishes the floor, the latest and the release Python
  (`tools/quality/python_matrix.py`) to the jobs that need them. GitLab declares two uv images, a floor image for
  `verify-python-quality` and a latest image for every other Linux job.
- `.ethos/profile.toml` binds the proof's Python gates to Nox sessions by name (`quality-3.12`, `coverage-3.12`,
  `tests-3.13`, `tests-3.14`) and to the Python of each runtime record.
- `pyproject.toml` requires `>=3.12,<3.15`; the Ruff carrier targets `py312`. ETHOS 0.2.0-beta.13 reads a
  repository's own `requires-python` lower bound and Ruff `target-version` and no longer fixes 3.12.
- The release runtime is Python 3.14.10 (`.config/mise/python-release`, `python:3.14.10-bookworm`); the native assets
  bundle it, so no installed release changes Python.
- The Ruff exception `PTH110` keeps `os.path.exists` because "on Python 3.12, Path.exists raises PermissionError under
  an unreadable directory". On Python 3.14.10 on this host, `Path.exists` and `os.path.exists` both return `False`
  for a path under a directory with mode 000 (read on 2026-12-05).

## Goals / Non-Goals

The goals and non-goals are the proposal's.

## Decisions

### D1. The matrix keeps its shape with one minor

`#RuntimeMatrix.python` becomes `["3.14"]`. Floor and latest stay what they are, the matrix's first and last minor,
and are now the same minor; a later supported minor joins by one entry and one GitLab image. `noxfile.py` reads them
as `PYTHONS[0]` and `PYTHONS[-1]`, since unpacking `MIN_PYTHON, *_, MAX_PYTHON` needs two entries.

Alternative: collapse floor and latest into one name everywhere. Rejected: it rewrites the GitHub matrix outputs, the
GitLab job images and their tests for no behavior, and the next supported minor would restore them.

### D2. One uv image per minor on GitLab

`pipeline.cue` declares `_uvPythonImages`, one digest-pinned uv image keyed by supported minor, and derives
`UV_PYTHON_FLOOR_IMAGE` and `UV_PYTHON_LATEST_IMAGE` from it by the matrix's first and last minor, so a floor or
latest minor without an image fails to compile. A middle minor needs no image because nothing reads one; CUE does not
refuse it, since a type-only field of the hidden declaration is evaluated only where it is read. The rendered pipeline
holds the same image in both variables; the declaration holds it once. Renovate's image rule matches any quoted image
literal in `pipeline.cue`, so it still finds it.

### D3. The proof's behavior gate runs `coverage` alone

`full` runs `coverage` on the floor and `tests` on every later minor, of which none remains. The `python-matrix` gate
runs the same: `coverage`, with its native outputs for `coverage-3.14`; the `tests-3.13` and `tests-3.14` outputs leave.
`tests` stays the session of each Forge's compatibility job, which runs it on its own platform. The gate's id and its
place in `code_correctness_map` do not change.

### D4. Static analysis and the lock at 3.14

`requires-python = ">=3.14,<3.15"`; Ruff `target-version = "py314"`; ty takes `--python-version` from the floor, so
it checks 3.14 semantics without another declaration. uv resolves `uv.lock` again without `--upgrade`, so no package
moves for age; only the markers and wheels for the dropped minors leave. Whatever Ruff and ty report at the new
target is fixed in the source it names.

### D5. `PTH110` leaves

Its reason was a 3.12 behavior that 3.14 does not have (Context), so the exception goes and the one `os.path.exists`
call becomes `Path.exists`.

### D6. Documents state the range by owner

README, CONTRIBUTING, the release policy and the responsibilities policy name the floor or the matrix without listing
minors, since the matrix owns them. Two descriptions keep a version for the declaration they govern: the OpenSpec
project context says 3.14, and the Renovate release-runtime rule says 3.14 because `.config/mise/python-release`, not
the support matrix, owns that version.
The three spec scenarios that list 3.12, 3.13 and 3.14 name the supported minors instead, so the CUE declaration stays
their one inventory.

## Risks / Trade-offs

- **A wheel for 3.12 or 3.13 no longer installs.** The product ships as native assets that bundle their Python; the
  wheel is a build and test intermediate. Nothing published changes until the next release.
- **Fewer hosted jobs.** One compatibility job per platform instead of three, and one fewer image in GitLab's caches.
- **New findings at the new target.** Ruff's and ty's 3.14 rules can report source that 3.12 accepted; D4 fixes them
  in the source.
