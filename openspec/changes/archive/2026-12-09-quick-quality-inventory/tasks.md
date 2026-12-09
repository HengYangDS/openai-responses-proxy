# Tasks

## 1. One owner for the marker expression

- [x] 1.1 `tools/quality/python.py` exports the marker expression as one module constant, and `behavior()` passes it instead of the inline literal; the full inventory's command is unchanged. Evidence: `e40403d0`, `PORTABLE_MARKERS` read by both call sites.
- [x] 1.2 `noxfile.quick` runs `tests/quality` under that constant; `mise run quick` passes with 584 passed, 26 deselected, and the whole task in 78-108 s on this host (`build/quality/quick-1.log`, `quick-2.log`).

## 2. The loop keeps its own selection honest

- [x] 2.1 `tests/quality/orchestration/test_sessions.py` asserts the `quick` session names `tests/quality` and the shared constant, and fails when either drifts; `tests/quality/orchestration/test_selection.py` reads the loop's directory selection instead of a lone module and keeps the toolchain markers it deselects reported. Both pass; the first failed with `AttributeError: no attribute 'PORTABLE_MARKERS'` before the change.
