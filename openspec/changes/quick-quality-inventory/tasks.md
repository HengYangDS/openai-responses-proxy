# Tasks

## 1. One owner for the marker expression

- [ ] 1.1 `tools/quality/python.py` exports the marker expression as one module constant, and `behavior()` passes it instead of the inline literal; the full inventory's command is unchanged.
- [ ] 1.2 `noxfile.quick` runs `tests/quality` under that constant; `mise run quick` passes and its pytest run reports 584 passed, 26 deselected, in about 34 s.

## 2. The loop keeps its own selection honest

- [ ] 2.1 `tests/quality/orchestration/test_sessions.py` asserts the `quick` session names `tests/quality` and the shared constant, and fails when either drifts; the test passes.
