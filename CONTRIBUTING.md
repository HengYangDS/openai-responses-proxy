# Contributing to OpenAI Responses Proxy

This guide is for repository development. Product use belongs in the
[README](README.md).

## Boundary

Contributions may change only the proxy data plane, native lifecycle, product
CLI, and repository-owned delivery system.

| Never mutate                                               | Reason                                                  |
| ---------------------------------------------------------- | ------------------------------------------------------- |
| Codex JSONL, SQLite, history, stored items, model metadata | Portability belongs at the network edge                 |
| Client configuration                                       | The proxy is not a client control plane                 |
| Provider credentials                                       | Credentials pass through; the proxy does not store them |
| Another repository environment                             | Verification must be reproducible from this repository  |

## Development environment

Requirements:

- `mise` at or above the minimum version declared in `.config/mise/config.toml`;
- Git and OpenSSH for release-provenance work.

`.config/mise/config.toml` selects the development Python, uv, Node, and standalone
verification tools. `.config/ci/graph/` owns the shared matrix, verification
commands and supply contract; `.config/ci/peers/` adapts them to each Forge.
The existing projector composes every CUE source in `.config/ci/` through the
locked native CUE executor. `.config/ci/python-versions` is the tracked matrix projection.
The release runtime in `graph/toolchains.cue` also projects
`.config/mise/python-release` and `.config/ci/linux-release-image`; Nox and CI
validate that same exact Python version and immutable Linux image.
`.config/ci/retained-steps.toml` is the projection that names each CI step ETHOS admits as a
retained shell program, with its digest computed from the projected step. Package
metadata in `pyproject.toml` does not select release execution.
Nox reads it and uses the uv backend to provision each isolated interpreter
session. Change the CUE declaration, then regenerate the matrix and both Forge
workflows:

```bash
mise exec -- uv run --locked --no-sync python -m tools.ci.project --write
```

Workflow checks use the original native Actionlint with ShellCheck and Pyflakes.
Mise locks the standalone executables; the Python quality group locks Pyflakes.
`workflow-supply` requires all three before `workflow-check` checks the generated
workflows. No Docker engine or disabled integration is needed. CUE owns branch
admission policy; `python -m tools.ci.admission` validates it without a long inline
script, avoiding [Actionlint's stdin defect](https://github.com/rhysd/actionlint/issues/650).

Bootstrap once:

```bash
mise install --locked
mise run bootstrap
```

`.config/mise/config.toml` and `.config/mise/mise.lock` own language runtimes,
standalone executables and the npm that installs the Node tools; the toolchain
binds npm to `.config/npm/npmrc`. `.config/miserc.toml` limits parent discovery,
but Mise reads the operator's global configuration at startup, before it, so
every tool that the repository runs is selected here, npm included.
The native uv configuration is `.config/mise/uv.toml`; Mise, Nox and both CUE
projections select it instead of discovering operator configuration. GitHub's
setup action reads its version requirement from the same file.
The same configuration pins the ETHOS release that governs this repository, in
ETHOS's own form: `"github:HengYangDS/ethos"` under `[tools]`, with
`locked_verify_provenance`, so every install verifies the provenance that the
lock records. Hosted commit admission installs that release. Locally, ETHOS
follows the pin forward once the release is installed, so governance and proofs
run it too. Move it with `ethos lane repair-paradigm --pin`, run from the new
release, and then `mise lock`; Renovate proposes no change to it.
`package.json` and `package-lock.json` own OpenSpec, Prettier, and their complete
npm graph. Governance invokes Node tools through `npm exec --offline`, so local,
GitHub uses the same repository installation as this host. Mise's
`lockfile_platforms` setting and uv's `environments` setting keep both locks to
the [supported platforms](docs/governance/release-and-change-policy.md#supported-platforms);
uv reads `environments` only from `pyproject.toml`, never from a `uv.toml` file.
The mise tasks pass the exact mise Python installation to uv and bind the
project environment to this worktree's `.venv`. An activated environment or
inherited Python override does not select the development interpreter. Nox owns
disposable `.nox/<session>` environments and selects compatibility interpreters
independently. Download caches may be shared; mutable environments are local to
their worktree or Nox session. Repeat bootstrap after dependency locks change;
editing checks do not reinstall Node dependencies. `quick`, `check`, `native`
and `release` first run `mise run environment`, which compares `.venv` with
`uv.lock` without writing and stops when they differ, naming `mise run fix` for
a changed `pyproject.toml` and bootstrap. `fix` changes the lock itself, and
the workflow tasks run in Forge governance jobs that sync one group, so neither
runs it.

Run the repository-owned gates:

```bash
mise run quick
mise run check
```

`quick` is the editing feedback loop. `check` calls Nox's `full` admission and avoids
rerunning `quick` or the behavior inventory that strict branch-aware coverage
already exercises on the lowest supported Python. Nox stops at the first failing session, and `full`
starts governance first, so a governance failure ends the check in seconds.

For a Change, the ETHOS full proof stands in for `check`, as the
[release policy](docs/governance/release-and-change-policy.md#quality) states.
Before queuing it, run `governance`, which is not a proof gate, so that a
failure costs seconds rather than a queued proof:

```bash
mise exec --locked -- uv run --locked --no-sync nox -s governance
```

When the Change edits the dependency proposal policy or a manifest or lock that
it reads, also run the two tasks under
[Dependency maintenance](docs/governance/release-and-change-policy.md#dependency-maintenance).
The proof runs its static gate, the `quality` session, before it is admitted to
the host, and its test gates afterwards. The landing then follows
[Forge operations](docs/guides/forge-operations.md#branches).

A source-only Change closes in one order: it refreshes its declared supply
and uv's and npm's locks ([Dependency maintenance](docs/governance/release-and-change-policy.md#dependency-maintenance)),
its implementation tasks are ticked, it is archived in its lane
(`ethos lane archive-change`), the full proof runs on the archived head, and the
lane lands. A Change that carries delivery stays active until that delivery
completes, and the [release policy](docs/governance/release-and-change-policy.md#quality)
states when it archives. The proof is a lifecycle precondition, not a task: a
task checkbox is never a substitute for it, and a Change never records its own
archive, landing or lane retirement as a completed task.

`mise run release` builds and verifies a native release asset without service
registration. `mise run native` additionally exercises the real host service
lifecycle; run it only on an explicitly authorized test host. Neither task
publishes a release or upgrades an installed product.

Hosted predecessor acceptance downloads the native asset from the same workflow
build rather than rebuilding it. To run that session locally, supply
`OPENAI_RESPONSES_PROXY_CURRENT_RELEASE_ASSETS`, the signed
`OPENAI_RESPONSES_PROXY_PREVIOUS_RELEASE_ASSET`, and its
`OPENAI_RESPONSES_PROXY_PREVIOUS_RELEASE_TRUST_ANCHOR`, then run
`mise exec -- uv run --locked --no-sync nox -s release_compatibility`.
The candidate directory must contain one complete current-platform asset set;
missing or mismatched inputs fail without a source-build fallback. Published
release acceptance separately requires the current release's signature trust.

A change that sets a new `VERSION` or alters the payload's shape makes
`tests/release/compatibility` prove the journey that the release meets from its
published predecessor: the handoff upgrade and rollback when the payload's shape
is unchanged, or the refusal and a fresh installation when it changes. Before
its proof, the change lists every reader of another release's archive, the
predecessor fixture of `release_compatibility` included, and runs that fixture's
admission locally against the published predecessor's assets. The journey
itself registers a host service, so it runs in the hosted
`Published release compatibility` jobs, or locally only on a host authorized
for `mise run native`.

Nox installs a non-editable wheel in isolated environments. Do not add
`PYTHONPATH`, user-site fallback, or another repository's virtual environment
to make a test pass.

Build output, verification results, temporary files, and their cleanup follow
the [evidence storage policy](docs/governance/evidence-policy.md#storage-and-retention).
Mutable output stays local to this worktree; ETHOS selects the shared storage
for its own evidence and coordination.

## Change method

```mermaid
flowchart LR
    R["Failing regression"] --> I["Minimal implementation"]
    I --> F["Focused tests"]
    F --> Q["Full gates"]
    Q --> C["Signed commit"]
```

- Add a failing regression before changing behavior.
- Keep expected failures free of traceback and warning noise.
- Let a timing assertion state liveness. Assert a product budget through the
  observation the product exposes, or — where it exposes none — say so in the
  test's comment; compare elapsed time with `LIVENESS_SECONDS` in
  `tests/serving/handoff/fixtures.py` and read it from a clock the test does not
  patch. The requirements "A test asserts a product budget where the product
  exposes it" and "A test's elapsed bound states liveness" in
  [quality boundaries](openspec/specs/quality-boundaries/spec.md) name the
  observations and the headroom rule.
- Keep statement and measured branch coverage strictly above 95% independently
  for the product package, repository tools, and Nox orchestration. Native
  coverage configuration owns those roots, including unexecuted namespace modules;
  one root's coverage cannot compensate for another. Branchless roots require
  statement evidence without inventing a branch denominator.
- Use `type(scope): imperative subject`; the `[commit_policy]` table in
  `.ethos/workspace.toml` owns the machine-enforced grammar.
- Preserve released history in Git, signed Forge records, the Changelog,
  completed OpenSpec lifecycle records, and admitted evidence. Keep historical
  carriers outside current mutation authority; remove only redundant current
  projections after their surviving semantics have an authoritative owner.

## Provider extension

The provider registry is
`src/openai_responses_proxy/providers/manifest.toml`.

| Extension                                     | Required change                                         |
| --------------------------------------------- | ------------------------------------------------------- |
| Ordinary OpenAI-compatible Responses provider | One `[providers.<slug>]` manifest table                 |
| Provider-specific wire behavior               | One pure policy module plus its manifest `policy` field |

An ordinary provider must not require:

- a CLI command;
- an environment variable;
- an installer case;
- a release-script branch;
- a provider-name switch in relay or protocol code.

Policy modules are pure. They do not own HTTP dispatch, mutable state,
credentials, host paths, or Forge identity.

## Source organization

| Package     | Responsibility                                                  |
| ----------- | --------------------------------------------------------------- |
| `cli`       | Public command grammar and human/JSON projection                |
| `providers` | Declarative provider registry and optional wire policies        |
| `protocol`  | Provider-portable request and response projection               |
| `relay`     | HTTP/SSE exchange, admission, retry, and cooldown               |
| `serving`   | Listener process, health, logs, and handoff protocol            |
| `lifecycle` | Artifact admission, install, supervision, reload, and uninstall |
| `runtime`   | Process-local configuration, bounded logs, and loopback control |

Tests mirror these semantic packages. New generic buckets, forwarding modules,
compatibility aliases, and one-caller abstractions require an independently
proved invariant; otherwise delete them.

Design deep modules: a small intent-oriented interface owns the corresponding
invariants, effects, rollback, and cleanup. Callers should not coordinate private
steps or repeat its policy. Split at independent responsibilities, not arbitrary
file-size targets; merge layers that only forward arguments without hiding
meaningful complexity.

Before adding any file, directory, schema, carrier, helper, abstraction, state,
or compatibility path, establish all three conditions:

1. Official OpenSpec artifacts and existing tool-native configuration cannot
   express the required behavior.
2. No existing authority can express it through deletion, reuse, merger, or
   simplification.
3. The new entity owns one necessary invariant and enables the replaced entity
   to be removed.

If any condition is unproved, do not add the entity. Convenience, historical
existence, and speculative future use are not necessity.

## Release

`VERSION` is the version source of truth. `CHANGELOG.md` records published
history, not planned work.

A changelog entry is written for the people who install, run or release the
proxy, following the format that `CHANGELOG.md` names in its preamble:

- Record notable changes only, described from the reader's side and with their
  reason. A commit message is not an entry, and one entry may cover several
  commits.
- Use the six change types. `Fixed` means the old behavior was a bug; `Changed`
  means it worked as intended and now works differently.
- Open a `Security` entry with its CVE identifier when it has one.
- Mark a breaking change with `**Breaking:**` and keep it with its type, usually
  `Changed` or `Removed`. The release policy names the interfaces that a major
  version covers.
- Mark a feature `Deprecated` in a release before the one that removes it, and
  name the release that will remove it.
- Describe a dependency update by its effect on these readers, or leave it out.
- Append a new entry at the end of its type, so that a section reads in the
  order its entries were written.
- State the releases that a refresh held back as what the named supply reading
  reported, in the past tense and with the reading's time. A later entry may
  move such a release, and the earlier entry stays true as a record.

GitHub is the repository's one publication peer:

```mermaid
flowchart TD
    S["Accepted source tree"] --> B["Native platform builders"]
    B --> R["One assembled and signed bundle"]
    R --> H["GitHub publication"]
```

Publication consumes the bundle that local Git produced and never rebuilds it.
A second peer would join as another projection of the same bundle, verified
separately and never as another installer dependency. See
[Forge operations](docs/guides/forge-operations.md).

## Review checklist

- [ ] Product and developer interfaces remain separate.
- [ ] Human and JSON output derive from the same result model.
- [ ] No personal identity, local path, credential, or private Forge coordinate is tracked.
- [ ] No provider identity drives generic behavior.
- [ ] Current docs match code, tests, CLI help, and release assets.
- [ ] Focused tests and all affected gates pass.

## Whole-repository review

Run both read-only reviews before every release that raises the major or minor
version of `VERSION`, over the head the release is built from, and whenever the
owner asks:

- the ponytail audit (`ponytail-audit` procedure) for bugs, risk, scale and
  code that should not exist;
- open-code-review for line-level findings, with the archive excluded.

Run the scan with open-code-review installed on the host (`ocr --version` names
it):

```bash
ocr scan --exclude 'openspec/changes/archive/**' --format json --audience agent --timeout 120 -o build/evidence/<review>-<yyyymmdd>/scan.json
```

The scan can end `aborted` without writing `scan.json`; keep the comments it
printed in the same directory.

Neither tool changes code. Write the output under
`build/evidence/<review>-<yyyymmdd>/`; its retention is the "Whole-repository
review output" row of [the evidence policy](docs/governance/evidence-policy.md).
Answer every finding in a Change: a diagnosed gap is fixed there with a focused
test, a declined finding becomes a decision with its reason in that Change's
design, and a wrong finding is withdrawn with its evidence in that same design.
The release Change that the review precedes names the review and where its
findings were answered in its proposal; the previous such release Change's
proposal names the last review.
