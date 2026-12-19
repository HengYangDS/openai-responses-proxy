# Design

## Context

The owner's rule (in `agentic-workstation-notes/rules/AGENTS.md`, "Positive contracts and minimal
verification") makes the complete accepted set the contract. ETHOS scans authored test files for
four Python negation forms and reports each line whose denied literal is held nowhere outside the
tests and history; this repository has 55 such lines in 28 files. Separately, the repository
declares one publication peer, GitHub, in `.ethos/release.toml`, after the archived Change
`remove-gitlab-forge` removed the GitLab peer; active prose and specs still name GitLab.

## Goals / Non-Goals

- Goal: every scanned test line either asserts the complete current set by equality or is covered
  by another positive assertion.
- Goal: three real boundaries keep their refusal, each declared as a set and asserted over it.
- Goal: active GitLab mentions remain only in history (archives, `CHANGELOG.md`, decision records).
- Non-goal: product behavior, CLI surface, wire protocol or release version.

## Decisions

### D1 — Restate by equality over the current set

Each flagged line states the complete current set instead of naming the retired value. Examples:

- CLI help: the `--json` option line for each `PUBLIC_COMMANDS` entry equals the exact rendered
  line; the set of option flags and of default annotations in the `reload` and `uninstall` help
  equals the exact current sets; the clean usage-error stream equals the exact product error text.
- Lifecycle: `RuntimeContext` dataclass fields and the projected environment key set equal their
  exact current sets; the rendered Linux unit equals its exact text; `install` module's public
  names equal the exact set.
- Quality: governance's complete quality-command arguments equal the exact tuple; the Ruff
  observation output directory lists exactly the files it writes; pytest configuration names its
  single owner; the architecture fixture's complete gap set equals the exact list; the quality job
  commands equal the exact commands.
- Protocol and relay: the diagnostic format equals its exact rendering; degraded projection output
  is parsed and equals the exact expected items; each relay test asserts the exact set of `event=`
  names the log holds.
- Repository and boundaries: the tracked root entries equal the exact carrier set; root
  configuration files equal `pyproject.toml`; the architecture fixture's gap set, the owner-module
  import sets and the runtime module list equal their exact sets.
- Release: publication and lifecycle module public names equal the exact sets; the Git proof
  environment equals its exact mapping; the signing workspace holds exactly its two files; the
  predecessor download command equals its exact script; the publication help lists exactly its
  four commands.

Deletion only when another positive assertion already proves the same thing:
`tests/quality/test_policy.py:117` denied a retired owner path (`.config/quality/policy/`) that
appears in no active document; the test already asserts the exact current pytest owner sentence,
so the negative line asserted no positive contract of its own. `tests/release/publication/test_proof.py:165`
is covered by `set(result) == {...}`. `tests/forge/workflows/test_release.py:127` is covered by
`source_manifest(destination) == expected`, which compares the complete tracked source inventory,
so the line is deleted.

### D2 — Declared refusal boundaries

Three negations express a boundary rather than a retired name. Each declares its refused input set
in its test fixture and asserts over that set:

- `tests/quality/repository/test_privacy.py`: the lifecycle owns no client state. The refused
  vocabulary is a fixture constant of client-interface phrases (the Codex application and its
  conversation/config names). Reason: the proxy is not a client control plane and must never read
  or prescribe Codex conversation state.
- `tests/quality/repository/test_publication.py`: `tools/release/tag_signature.py` must take the
  trust anchor only from its explicit caller input. The refused set names inherited trust sources:
  installer packaging paths, a user home path and the default SSH key directory. Reason: an
  implicit ambient path or credential would become release trust authority without being named by
  the caller.
- `tests/release/test_metadata.py`: release metadata is Forge-neutral and accepts no Forge selector.
  The refused set is the legacy selector option names (`--provider`, `--forge`, `--peer`), each
  refused with a nonzero usage exit. Reason: release identity must not depend on a publication
  provider.

The refused literals are declared in the fixture so the boundary stays executable without being a
stacked absence patch.

### D3 — GitHub-only active surface

`.ethos/release.toml` declares GitHub alone. Active specs state the GitHub-only set positively
where they named a GitLab peer, runner, image or pipeline: GitHub jobs, the GitHub workflow, its
runner selectors, the Linux release image, the Python matrix, the release runtime, signing and
metadata validation. Requirements that named either or both Forges or an ARM Docker executor are
restated for the declared GitHub peer; the remaining references to "a Forge" state a property of
any declared peer and name no second peer.

GitLab stays in these history carriers and is not rewritten:

- `docs/decisions/dr-0004-local-first-independent-forge-release.md` lines 17 and 31: the decision
  record written when two independent peers were chosen. A decision record records the decision as
  made; the active peer set is owned by `.ethos/release.toml`.
- `docs/decisions/dr-0006-semantic-fit-before-framework-adoption.md` line 280: a past measurement
  citation naming a pipeline that existed then.
- `CHANGELOG.md` and `openspec/changes/archive/` (including `remove-gitlab-forge`).

Active files rewritten:

- `.config/ci/retained-steps.toml` and `.config/ci/peers/retention.cue`: the retained-step
  evidence prose keeps the two GitHub job facts and drops the GitLab job sentence; the CUE
  projection and the TOML projection stay identical and the retained digest, computed from the step
  text, is unchanged.
- `tests/quality/orchestration/test_sessions.py`: the comment describing a host outside the release
  inventory names no Forge.
- `tests/release/artifact/test_format.py`: the comment describes GitHub leaving retired assets
  undownloaded.
- `tests/release/artifact/test_bundle.py`: the fixture checkouts become `primary-runner` and
  `github-runner`, and the second installed distribution uses `secondary` at `/runner/secondary`,
  keeping the distinct-roots property.
- `tests/forge/test_audit.py`: the second fixture bare remote is renamed `mirror`, the generic peer
  the audit already models.
- `tests/forge/test_dependency_proposals.py`: the Renovate discovery list keeps the GitHub and
  root locations the repository uses.
- `tests/release/publication/test_commands.py`: the help text's command-line set equals the exact
  declared set `{bundle, github, predecessor, verify}`.
- `tests/quality/test_policy.py`: the `ty` output format is the tool's GitHub annotation format,
  the tool's structured format for the declared peer (see D4).

### D4 — ty output format

ty's `gitlab` value is the name of an upstream output format (GitLab Code Quality JSON), not a
published peer. ty 0.0.102 offers `full`, `concise`, `gitlab` and `github`; it has no JSON format.
The test needs the rule name `invalid-explicit-return` from a structured stream, so it uses
`github` annotation output and matches `::error title=ty (<rule>),` against the exact rule set
(empty for the valid file, `{"invalid-explicit-return"}` for the invalid one).

## Risks / Trade-offs

- Equal complete sets are stricter than absence checks: a future intentional change to help text,
  environment keys, commands or file lists must update these assertions. That is the rule's intent.
- Spec wording for hosted jobs must match `.github/workflows/verify.yml`; the scenarios are
  rewritten from the workflow, not from memory.

## Migration

No runtime migration. The Change edits tests, specs and retained-step evidence prose only.
