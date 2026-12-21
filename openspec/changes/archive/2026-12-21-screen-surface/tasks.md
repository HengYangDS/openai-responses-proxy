# Tasks

## 1. Screen Surface repair

- [x] 1.1 Write failing tests in `tests/cli/presentation/test_screen_surface.py` for: `write_stdout`, `write_stderr`, `emit_line`, `render_document` (two-space indent, sorted keys, one trailing newline, JSON round-trip) and `emit_document`; and a source check that the 16 touched files and `presentation.py` match none of the ETHOS Python screen forms (`print(` without `file=sys.stdout`, `sys.stdout.write(`, `print(..., file=sys.stderr)`, `sys.stderr.write(`, and a `json.dumps(` without `indent` on standard output). Update `tests/release/publication/test_cli.py` to parse the failure document and check its indent. Done when the new tests fail for the missing functions and the source check names the current direct writes (8d1e3c9a; the compact-JSON guard was added with the review answer).
- [x] 1.2 Add the writer to `src/openai_responses_proxy/cli/presentation.py` and route every write in the 16 files through it, keeping text, keys and exit codes as they are (D1–D3). Done when the CLI, release, quality, forge and performance suites pass and the source check reports no direct write (8d1e3c9a).
- [x] 1.3 Run `mise run quick`, `ruff format --check` and `ty`; run the ETHOS source gap scan against the lane and confirm `total 0`. Done when all pass with no gap (quick 652 passed, scan total 0).
- [x] 1.4 Independent review of the whole change; answer findings in code or design. Done when the reviewer reports no unresolved finding (review at 8d1e3c9a; answers 89ffd28e; re-check resolved all six, no new finding).

The full proof, the archive and the landing are lifecycle steps this file does not record as
tasks (CONTRIBUTING, "A source-only Change closes in one order").
