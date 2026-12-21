# Proposal

## Why

The ETHOS Screen Surface standard (`docs/governance/product-design-contract.md` in the ETHOS
source) asks each repository to write its screen streams from one presentation module, to render
a machine document as a two-space-indented JSON object on standard output, and to send
diagnostics to standard error separately. The paradigm report against this repository at
`6b498dd9` names 21 gaps in 16 files:

- `screen-output` (13 files): `src/openai_responses_proxy/cli/application.py`,
  `tools/forge/audit.py`, `tools/quality/branch_coverage.py`, `tools/quality/hard_coding.py`,
  `tools/quality/release_age.py`, `tools/quality/repository/__main__.py`,
  `tools/quality/responsibilities.py`, `tools/quality/supply.py`,
  `tools/release/artifact/__main__.py`, `tools/release/artifact/bundle.py`,
  `tools/release/metadata.py`, `tools/release/publication/__main__.py`,
  `tools/release/tag_signature.py`.
- `structured-logging` (8 files): the same `cli/application.py`, `tools/quality/release_age.py`,
  `tools/release/artifact/__main__.py`, `tools/release/publication/__main__.py`,
  `tools/release/tag_signature.py`, plus `tools/performance/verify.py`,
  `tools/quality/governance.py`, `tools/quality/npm_supply.py`.

Each of them writes standard output or standard error directly (`print`, `sys.stdout.write`,
`sys.stderr.write`), and five write a compact one-line JSON document on standard output that no
consumer can read as one object per invocation with a two-space indent.

## What Changes

- `cli/presentation.py` gains the repository's one screen writer: `write_stdout`,
  `write_stderr`, `emit_line`, `render_document` (JSON, two-space indent, sorted keys, one
  trailing newline) and `emit_document`. A test matches the ETHOS paradigm patterns against the
  module and the 16 files, so a reintroduced direct write fails here before the next scan.
- Every direct standard output write in the 16 files goes through `emit_line` or
  `emit_document`; a compact JSON document becomes a two-space-indented document with the same
  keys, key order and values.
- Every direct standard error write goes through `write_stderr` with the same text and exit
  codes; the CLI failure JSON on standard error keeps its shape and becomes indented with the
  same `error` key; the `recover` wait notice stays one line on standard error in the human form
  only.
- Existing tests that matched the compact one-line JSON text as a substring parse the document
  with `json.loads`; the exact-line assertions for human and tool output stay unchanged.

Not breaking: the command grammar, exit codes, JSON keys and values, and the human frames are
unchanged; no dependency is added and `.ethos/profile.toml` is untouched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No bound capability spec owns screen output; the Change sets `skip_specs: true`.

## Impact

- `src/openai_responses_proxy/cli/presentation.py`
- `src/openai_responses_proxy/cli/application.py`
- `tools/forge/audit.py`
- `tools/quality/branch_coverage.py`
- `tools/quality/governance.py`
- `tools/quality/hard_coding.py`
- `tools/quality/npm_supply.py`
- `tools/quality/release_age.py`
- `tools/quality/repository/__main__.py`
- `tools/quality/responsibilities.py`
- `tools/quality/supply.py`
- `tools/release/artifact/__main__.py`
- `tools/release/artifact/bundle.py`
- `tools/release/metadata.py`
- `tools/release/publication/__main__.py`
- `tools/release/tag_signature.py`
- `tools/performance/verify.py`
- Tests: `tests/cli/presentation/test_screen_surface.py`, `tests/release/publication/test_cli.py`,
  `tests/quality/test_policy.py`.
- Acceptance: the writer and CLI tests, the quality, forge, release and performance suites, the
  ETHOS source gap scan reporting `total 0`, then the Change's full proof and hosted CI. This
  Change states no release, installation or runtime-acceptance claim.
