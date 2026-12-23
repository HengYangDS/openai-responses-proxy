---
subject: openai-responses-proxy:release-and-change-policy
role: policy
state: canonical
relations:
  part_of: README.md
---

# Release and Change Policy

This document defines current invariants. Git, Forge records, the Changelog,
OpenSpec lifecycle records, and admitted evidence preserve history within their
own authority boundaries. Historical material does not become current product
authority merely because it remains retained.

## Authority

1. Current user instruction.
2. Source, tests, `VERSION`, CI, and release policy.
3. Current canonical documentation.
4. OpenSpec change records and evidence.
5. Installed projections and logs.

A current document must not carry a delivery-lane status or incident narrative.

## Branches

| Ref           | Local | Remote                     |
| ------------- | ----- | -------------------------- |
| `main`        | Yes   | Yes; protected default     |
| `dev`         | Yes   | Yes; protected integration |
| `proposal/*`  | Yes   | Yes                        |
| `candidate/*` | Yes   | No                         |
| `work/*`      | Yes   | No                         |

Pre-push rejects every remote branch outside the whitelist. Release tags are
local product objects published unchanged to either optional Forge.

## Change admission

```mermaid
flowchart LR
    S["Scoped change"] --> T["Failing test"]
    T --> I["Implementation"]
    I --> P["Focused proof"]
    P --> F["Full gates"]
    F --> L["Land"]
    L --> R["Release if versioned"]
```

- Use one active atomic OpenSpec change for material product work.
- Keep source, tests, docs, and specification synchronized.
- Keep `tasks.md` as dependency-ordered, actionable checkboxes. Each task
  states its bounded work and completion test; preserve stable task identities
  and truthful completion states. Reference detailed execution and evidence
  through their existing Git, CI and native Attestation owners. Update task
  text only when its action, acceptance or state changes; retain current
  dependency and review information when it is needed to execute pending work.
- Complete and archive OpenSpec changes through the declared lifecycle after
  canonical specifications and durable decisions absorb their surviving
  semantics. Archived changes remain historical inputs, not mutation authority.
- Source acceptance, release delivery, and whole-Change completion are distinct.
  Exact applicable proof and current authority admit a releasable increment.
  A delivery-inclusive Change remains active while publication, installation, or
  actual-use obligations consume that increment; archive follows their completion.
  A source-only Change may archive earlier. Repair an open obligation in its
  existing Change; a defect discovered after archive starts a successor Change.
  Never rewrite an immutable published tag when recording later acceptance.
- A release Change records its publication after the publication exists. Once
  its review is answered it commits the release record, creates and publishes
  the signed tag, creates the Releases its declared topology selects from the
  one verified bundle and reads them back, ticks its publication tasks from
  that evidence, then archives and proves the archived head. A task ticked
  before its evidence exists is a claim ahead of it, and such a tick never
  admits an archive.
- Do not preserve aliases, facades, or compatibility residue without a current requirement.
- Do not write personal identity, local path, credential, key, fingerprint, or private Forge coordinate into product source.

## Commit admission

ETHOS owns the common Conventional Commit grammar and requires an SSH signature
on every commit. `.ethos/workspace.toml` restricts only the repository's semantic
`scopes`; it does not restate the grammar, signing policy, or branch roles.
`.ethos/release.toml` selects the release mirror and independent publication peers.

The original ETHOS commit-msg, integration, replay and pre-push consumers enforce
this policy against exact objects and an external trust anchor. Repository source
quality does not reimplement Git admission. Hosted commit admission must use
`ethos hook commit-range` with exact event objects and operator-managed trust;
source tests, a parsed signature envelope, or a green quality job cannot replace
that evidence. Native product and release acceptance remain separate.

## Decision records and names

- OpenSpec authorizes a bounded change; `docs/decisions/` preserves only its
  durable rationale. Do not duplicate specifications, task status, or incident
  narratives in a Decision Record.
- Project-owned Decision Records use
  `dr-<four-digit-sequence>-<concise-kebab-case-description>.md` and the matching
  `DR-<sequence>` title.
- Project-owned prose, scripts, modules, fixtures, and tests use concise names
  that identify their semantic owner and responsibility. Generic buckets such
  as `common`, `helpers`, `misc`, `shared`, or an unexplained bare sequence are
  invalid.
- Ecosystem protocol names remain unchanged: examples include `README.md`,
  `CHANGELOG.md`, `pyproject.toml`, `__init__.py`, and OpenSpec carrier names.
- A Decision Record is required for durable product boundaries, foundational
  architecture or dependency choices, compatibility and retention policy,
  release trust, security posture, or another costly-to-reverse ruling.

## Quality

Each tool-native configuration is the sole policy owner for its concern. Under
the ETHOS repository paradigm, tool configuration lives under
`.config/checks/<tool>/` with the tool's native file name, and repository-owned
parameters live beside it as `policy.toml`; `.config/checks/pytest/pytest.toml`
therefore owns test discovery and warning policy. Every invocation passes these
paths explicitly. ETHOS and Nox read the canonical secret-scanning policy directly,
without a root pointer or a second configuration owner. Nox executes those owners,
`.ethos/profile.toml` registers gates, and CI/hooks only project them.

Required local evidence includes:

```bash
mise exec --locked -- uv run --locked --no-sync nox -s full
mise exec --locked -- uv run --locked --no-sync nox -s release
```

The explicit `mise exec --locked --` boundary makes the repository-selected
toolchain authoritative in interactive shells, agents, and other non-login
processes alike.

`quick` is optional feedback, not a second admission graph. `full` composes the
locked governance tools and the strict quality and coverage owner on the lowest
supported Python; with one supported minor, that coverage run is the whole local
behavior run.

For a Change, the ETHOS full proof stands in for `full`. Its gates in
[`.ethos/profile.toml`](../../.ethos/profile.toml) run the `quality` and
`coverage` sessions on the lowest supported Python; the compatibility `tests`
session runs only in the hosted Python matrix job. The Change runs `governance` in
addition to the proof and does not also run `full`.
[CONTRIBUTING](../../CONTRIBUTING.md) gives the order.

Statement and measured branch coverage must each be strictly above 95%.
Warnings are errors. Product and development dependencies come from this
repository's locked environment.

## Dependency maintenance

[Renovate](../../.config/checks/renovate/renovate.json5) is the one dependency
proposal policy. It reads the authored manifests, locks and CUE declarations:
`pyproject.toml` with `uv.lock`, the npm tool manifest with its lock, the Mise
configuration with its lock, `uv.toml`, and the CUE supply contract with the registry images. The generated GitHub workflows are projections, so the Forge's
native updater does not own proposals, and the repository has no Dependabot or
Forge-discovered Renovate configuration.

- The repository declares its release age once, in whole hours: Mise's own
  `minimum_release_age` in `.config/mise/config.toml`. `mise run fix` fills the
  policy's root age, uv's `exclude-newer`, npm's `min-release-age` in
  `.config/npm/npmrc` and npm's `npm_config_min_release_age` in the Mise
  `[env]` from it, and refreshes `uv.lock`, which uv checks against its age;
  `mise run check` fails while one of them differs. Under Mise npm reads the
  environment value before its configuration files. To change the age, edit
  that one line and run `mise run fix`. npm counts whole days, so it holds a
  release for the days that cover the declared hours, and an age of zero
  leaves uv's and npm's lines out.
- Apart from a security fix, ETHOS alone skips the release age. Mise's own `minimum_release_age_excludes` in
  `.config/mise/config.toml` names it, and the supply reading follows that list.
  ETHOS sets no wait for its own releases, Renovate proposes no edit of its pin,
  and each move is a Change with a full proof. Another name in the list needs a
  Change of its own; a repository test compares the list with its complete set.
- Above zero, Renovate adds its default buffer of 30 minutes, and a registry
  that publishes no release time, such as GitHub's container registry, leaves
  its releases held: a refresh takes one after reading its age from the
  publisher's release record. A datasource that dates a release by a day, as
  `node-version` reads nodejs.org's index, would hold it from the start of that
  day instead, so a package rule sends that lookup to the publisher's releases
  and the age runs from the publication.
- Packages that only a lock pins, as dependencies of declared ones, get no
  proposal. A lock refresh moves them under the age that `mise run fix` fills
  for uv and npm.
- A security fix skips the release age and the proposal queue. It still needs
  signatures, the current-commit tests and Change admission. uv and npm know no
  advisory, so the change that takes a fix younger than the age names every
  young package that the fix needs in uv's `exclude-newer-package`, or resolves
  it in npm with the age set aside for that one command. uv checks its lock
  against an exemption that gives a package a time of its own, not against one
  that only sets the age aside (`false`). Its maintainer removes it at the
  first refresh after those releases have passed the age. It is the only other
  age setting that `mise run check` admits in uv's or npm's configuration.
- Python packages and npm tools form separate groups. uv moves with its required
  version and the registry images that carry it. The development runtime moves
  with the release Python image and stays on Python 3.14.
- Only minor and patch updates of stable Python packages and npm tools, at
  version 1.0 or later, may merge automatically. Toolchains, Actions, images,
  pre-1.0 and major versions need deliberate admission.
- Proposals target `dev` from `proposal/dependencies/`, one at a time.

`mise run supply` reads those declarations from the files that own them and reports what has passed the
age plus Renovate's 30-minute buffer; `mise run supply:write` records the reading in
`docs/evidence/supply-reading.json`, and a repository check fails while that reading is absent, names
another version of a declared pin, records a move it did not apply, or predates an active Change. A pin that
`.config/checks/supply/policy.toml` `[hold]` keeps in place records its admitted release and reason in the reading
instead of a move; removing its entry lets it move at the next refresh.

Every change refreshes the supply at its close, whether or not a maintenance
run preceded it: before it is archived, its lane reads every declared input
from its declaration and each input's newest stable release, and moves each pin
to its newest stable release that has passed the release age plus Renovate's
30-minute buffer, so a hand refresh and a proposal agree on what has passed. An
exempt pin moves to its newest stable release at publication.
The lane then refreshes uv's and npm's locks in the repository's environment,
`mise exec --locked -- uv lock --upgrade` and
`mise exec --locked -- npm update --package-lock-only`, which is what makes each
read its declared age, and reads what moved from each lock's own diff: npm 12
reports a lock-only update as up to date under `--dry-run`. A package that only
a lock pins appears in no declaration, so reading the pins alone leaves it
behind. It moves only as far as its declared parents admit, and a pre-1.0 or
major move needs the same deliberate admission as a pin. The refresh never
lowers a version that a previous change admitted younger than the age, such as
a security fix, so its diff is read for removals as well as moves. Mise's own
`mise.lock` follows the toolchain pins that its declaration names and stays
outside this refresh. An input that the rule on kind above holds for deliberate
admission is admitted by the change's own evidence. The archived head carries
the moves, so its proof covers them. A newer release still inside the age waits
for the next change's refresh. ETHOS's pin moves in the same refresh, written by
its own command, `ethos lane repair-paradigm --pin`.

A maintenance run computes candidates against one selected Forge with
Renovate's `--dry-run=full` and publishes nothing. The Work Lane owner admits
the exact paths, regenerates locks and projections, and signs the result.
Publication gives the GitHub Release the signed object the tag names, so no
second copy of one change can disagree with it. Validate the policy and its offline inventory
with the cached pinned image, which needs a local Docker engine and runs
without network, credentials or writable source:

```bash
mise run dependencies:check
mise run dependencies:inspect
```

## Local-first closure

A clean accepted checkout can build, verify, install, exercise, and uninstall
the current-platform native product without either Forge. Local success does
not imply hosted publication.

## Publication peer

```mermaid
flowchart TD
    S["Same signed Git objects"] --> P["Review proof"]
    S --> B["Complete native bundle"]
    B --> G["One checksum and signature"]
    G --> GH["GitHub publication"]
    GH --> A["Read-only verification"]
```

GitHub is the repository's one declared publication peer. It hosts the review
proof, the tag, the Release, and the published assets, and it observes the same
commit and annotated tag objects as local Git.

Product construction is independent of Forge publication. The admitted native
builder for each platform creates that platform's asset pair. One product
assembler then verifies the complete inventory, creates `SHA256SUMS`, and signs
the resulting bundle once. Publication consumes, verifies, uploads, and
re-downloads those exact bytes; no Forge may build, subset, repackage, or
re-sign the bundle.

A second peer would join as another projection of the same bundle, with its own
transport credential, account verification, CI, and Release API. It would be
verified separately and never as another installer dependency. Until then the
verification commands read one peer, and one peer's success is the complete
publication result.

## Supported platforms

The product supports macOS on ARM64 and Linux. Releases publish the
`macos-arm64` and `linux-x86_64` assets, which `RELEASE_PLATFORMS` in
`src/openai_responses_proxy/product_identity.py` declares;
`.config/ci/graph/platforms.cue` names each platform's runner.
Windows and Intel macOS are not supported from 7.0.0 on; 6.0.3 is the last
release with a Windows asset. `RELEASE_PLATFORMS_SINCE` declares that version:
publication verification of an earlier release checks the supported platforms'
assets and ignores the others, and from that version on a release carries
exactly the supported set.

## Release identity

`VERSION` owns the strict SemVer release identity. `CHANGELOG.md` follows the
format its preamble names: Keep a Changelog, versioned by Semantic Versioning,
with one leading `Unreleased` section, canonical change categories, and released
sections in descending SemVer order. The preamble names neither convention's
version: ETHOS records it once for every governed repository, in its
repository-paradigm requirement that governed repositories keep a version
identity. Every local
product tag appears once in the Changelog, and every released section names a
real product tag except for the current version while its release commit is
being prepared. The exact tag, `VERSION`, first released section, and `HEAD`
must agree before publication. Failed tags and runs are retained; a repair uses
a later version and never rewrites published provenance.

A major version marks a breaking change to one of the interfaces that users
rely on: how clients address and reach the listener; the command line and its
JSON output, including installation, upgrade, rollback and handoff; the
installed payload's format; and the supported platforms. Each such change is
marked `**Breaking:**` in the Changelog.

Commit and tag identity is one protected product execution input. The declared peer
must accept its public key and verified email. Transport credentials and
Release API credentials remain provider-local and never alter Git objects.

## Installation

Installation consumes one verified native asset and one external trust anchor.
It has no GitHub, CI, or source-checkout dependency.

The installer must:

1. verify asset identity and signature;
2. verify the complete candidate native bundle;
3. prepare an owned transaction and commit exact payload files;
4. prewarm the exact committed executable within the rollback domain;
5. bind native supervision to the committed executable;
6. prove one accepting native listener through transactional handoff;
7. finalize or retain an explicit recovery-required state.

Prewarm uses one private executable role owned by the product runtime. Public
CLI commands and options are not an installer-to-successor protocol. A
historical installer that predates this role is crossed once by invoking the
verified successor executable; it does not justify a public compatibility
alias or a second installer.

## Runtime operations

| Command             | Mutation                                    | Proof boundary                          |
| ------------------- | ------------------------------------------- | --------------------------------------- |
| `status`            | None                                        | Installed payload and listener evidence |
| `doctor`            | None                                        | Classified local lifecycle checks       |
| `reload`            | Handoff with supervisor rebind, or start    | Exact successor and supervisor identity |
| `install`           | Payload replacement, or supervision restore | Verified asset and successor            |
| `rollback`          | Predecessor restore                         | Selected retained generation            |
| `recover`           | Transaction resume                          | Active transaction and runtime evidence |
| `uninstall`         | Service removal                             | Exact owned process exit                |
| `uninstall --purge` | Owned payload removal                       | Valid manifest inventory                |

No lifecycle command edits a client or conversation.

## Upstream changes

Upstream work is admitted through the smallest semantic owner:

1. Prefer direct client-to-provider use when the protocol is already sound.
2. Name the upstream in the client's base URL when the existing portable
   Responses contract is sufficient; this needs no proxy release.
3. Add a recovery keyed by the response only for a captured, reproducible wire
   incompatibility, never keyed by the upstream's name.
4. Treat new authentication or invocation protocols as explicit architecture
   changes rather than provider-name conditionals.

Every such recovery requires portable baseline tests, the minimal failing
fixture, a bounded behavior contract, and current runtime evidence. It must not
add client configuration, secret storage, implicit fallback, or conversation
state.

## Closeout

A delivery lane may be removed only after exact owner-bound closeout proves:

- clean worktree;
- integrated or tree-represented content;
- no active path user;
- no live lease;
- exact final head and branch identity.

A clean directory or idle process is not retirement authority.
