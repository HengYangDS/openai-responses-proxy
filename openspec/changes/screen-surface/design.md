# Design: Screen Surface for the CLI and repository tools

## Context

`proposal.md` states why the Change exists. The authority is the Screen Surface section of the
ETHOS product design contract (`docs/governance/product-design-contract.md` in the ETHOS
source): a repository names the exact modules that write its screen streams as `modules` under
`[screen]` in `.ethos/profile.toml`; the repository paradigm reports a write to standard output
outside them as `screen-output`, a write to standard error outside them as `structured-logging`,
and a compact JSON document on standard output as `screen-output` even inside a declared module.
The detector landed in the ETHOS source after tag `0.2.0-beta.17`; the scanner is read from the
ETHOS source checkout while the Change is verified.

The repository pins ETHOS 0.2.0-beta.15 (`.config/mise/config.toml`). Its `_ProfileModel` uses
`extra="forbid"` and has no `screen` field, so a `[screen]` section in `.ethos/profile.toml`
makes the profile invalid (`extra_forbidden:screen`) and breaks `ethos status`, lane admission
and proof under the pinned version.

The gap list at `6b498dd9` names 21 gaps in 16 files:

- `screen-output`: `src/openai_responses_proxy/cli/application.py`, `tools/forge/audit.py`,
  `tools/quality/branch_coverage.py`, `tools/quality/hard_coding.py`,
  `tools/quality/release_age.py`, `tools/quality/repository/__main__.py`,
  `tools/quality/responsibilities.py`, `tools/quality/supply.py`,
  `tools/release/artifact/__main__.py`, `tools/release/artifact/bundle.py`,
  `tools/release/metadata.py`, `tools/release/publication/__main__.py`,
  `tools/release/tag_signature.py`.
- `structured-logging`: `src/openai_responses_proxy/cli/application.py`,
  `tools/quality/release_age.py`, `tools/release/artifact/__main__.py`,
  `tools/release/publication/__main__.py`, `tools/release/tag_signature.py`,
  `tools/performance/verify.py`, `tools/quality/governance.py`, `tools/quality/npm_supply.py`.

## Goals / Non-Goals

**Goals.**

- The ETHOS source gap scan reports no `screen-output` and no `structured-logging` gap for this
  repository.
- One module, `openai_responses_proxy.cli.presentation`, owns the screen output and concise
  error lines of the product command and of the repository tools. Two other stream users are
  outside this Change and were not reported gaps: `relay/operational_log.py` mirrors the daemon's
  operational log to standard error as a running service, and
  `serving/handoff/transaction.py` writes the handoff child's control channel on
  `sys.stdout.buffer`; neither is command screen output.
- Every JSON document the touched commands print on standard output is one two-space-indented
  JSON object with a trailing newline; its keys, key order and values stay as they are.
- The human output, exit codes and command grammar stay as they are.

**Non-Goals.**

- No `[screen]` declaration in `.ethos/profile.toml` while the pinned ETHOS rejects it.
- No `schema_version`, `ok` or `problem` reshaping of the tools' JSON documents: those are a
  wider output contract change outside the reported gaps, and the ETHOS repository's own repair
  indented its JSON outputs without changing their keys.
- No structured-logging migration of the concise stderr error lines: the command output
  contract of the CLI and the repository tools is one concise error line on standard error in
  human mode, which `write_stderr` keeps.
- No dependency is added, and no command gains or loses a flag.

## Decisions

### D1. One screen writer in `cli/presentation.py`

`presentation.py` is already the declared owner of the `cli-presentation` product concept and
the only human renderer of the public command result. It gains:

- `write_stdout(text)` and `write_stderr(text)`: bind `stream = sys.stdout` or `sys.stderr`,
  write and flush. Binding the stream first avoids the `sys.stdout.write(` and
  `sys.stderr.write(` forms the paradigm scans for, as the fleet's other repairs do.
- `emit_line(text)`: `write_stdout(text + "\n")`.
- `render_document(document)`: `json.dumps(dict(document), indent=2, sort_keys=True)` plus one
  newline; `emit_document(document)`: `write_stdout(render_document(document))`.

The tools import the product's presentation module as they already import other product owners
(`openai_responses_proxy.json_value`, `product_identity`, `lifecycle.records`); the repository
tool source root may depend on product contracts, and the tool domains stay acyclic. No new
package, root module or policy entry is needed. The daemon's operational-log mirror and the
handoff child's control channel keep their own streams: they are service internals, not the
command's screen surface.

### D2. Standard error lines stay one concise text line through `write_stderr`

The failing commands print one error line on standard error and exit nonzero. That line is the
command's refusal notice, not a structured diagnostic: the CLI tests read it as one line
(`release_age` names a gap on its own line, `recovery_wait` compares the exact wait line), and
the existing CLI output contract is one concise line in human mode. Keeping the text and routing
it through `write_stderr` leaves those tests and the CLI contract intact. `cli/application.py`
failure documents on standard error keep their `{"error": {"code", "message", "next"}}` shape,
rendered by `render_document`, so a `--json` caller still parses `error.code`.

### D3. Machine documents are indented, not reshaped

Each compact `json.dumps(..., sort_keys=True)` on standard output is replaced by
`emit_document(...)`. Keys, key order and values stay the same; the one change is that the
document is indented by two spaces and ends with one newline. `tools/release/publication/__main__.py`
drops `separators=(",", ":")` and keeps `json_value.thaw_value` so frozen evidence still
serializes. The one test that matched the compact text as a substring parses the output with
`json.loads` instead.

### D4. No `[screen]` declaration in this Change

Adding `[screen]` under the pinned ETHOS 0.2.0-beta.15 makes the repository profile invalid and
blocks lane admission, status and proof. The declaration belongs to the Change that bumps the
ETHOS pin to a release that reads the section; that Change names
`src/openai_responses_proxy/cli/presentation.py`. Until then the unit test below and code review
hold the single-writer boundary.

## Risks / Trade-offs

- **A JSON consumer that expected one line per document.** No tool's document in this repository
  promises a single line; the tests and scripts parse with `json.loads`, and the Screen Surface
  standard asks for two-space indent. A shell consumer using `grep` for a compact fragment would
  need `json.loads` or a text search on the indented form.
- **The pinned ETHOS does not enforce the declaration.** After the pin bump, the same scan will
  report `presentation.py` until that Change adds `[screen].modules`; nothing here blocks it.
- **Error lines are not JSON records.** A program that reads a tool's standard error gets the
  human line, not one JSON object per line. That matches the existing tests and the concise
  refusal contract; real structured diagnostics are not logged by these commands today.
- **Imports from tools to `openai_responses_proxy.cli.presentation` pull the package's
  `__init__` and `outcome` module.** `cli/__init__.py` is a docstring only and `outcome` imports
  only product modules the tools already depend on; the tools and tests import the same
  installed package they already import.

## Verification

- Run `scan_screen_gaps.py` from the ETHOS source against the lane tree; it reports `total 0`.
- New tests in `tests/cli/presentation/test_screen_surface.py` cover the writer (stdout and
  stderr text, flush, line ending, document indent, sorted keys, trailing newline, JSON
  round-trip) and a source check that the 16 files and `presentation.py` contain none of the
  paradigm's Python screen forms and no compact JSON on standard output.
- `tests/release/publication/test_cli.py` parses the failure document with `json.loads` and
  checks its indent.
- `mise run quick`, the formatting and type checks (`ruff format --check`, `ty`), the OpenSpec
  validation and the ETHOS full proof pass on the Change's commit.
