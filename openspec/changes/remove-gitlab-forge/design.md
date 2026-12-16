# Design

## Context

The repository publishes to one Forge. The owner decided this on 2026-12-16
(「现在就拆，只在 GitHub 发」), following the earlier standing instruction
「完成后，完全去掉 Gitlab 这一远端，对应的远端仓库也删除掉，只保留 Github 这一侧」.
The local `gitlab` remote was removed and the queued GitLab dev push was
withdrawn, so no GitLab pipeline runs any more; GitLab dev stands at `aefb072e`.

The repository had not followed that decision. `.ethos/release.toml` declared a
GitLab publication peer, `.config/ci` projected `.gitlab-ci.yml`,
`tools/release/publication/gitlab/` published Releases, and publication
verification required two Forges to agree.

Publication verification as written cannot report success on one peer. Three
mechanisms in `tools/release/publication/evaluator.py` assume two:

- `_common_payloads_equal` returns `False` unless both providers are present.
- `tag_object_equal`, `commit_equal`, `tree_equal`, `assets_equal`,
  `trust_anchor_equal` compare GitLab against GitHub, so each reads `False` with
  one peer.
- `verified` requires all five, so a correct single-peer release reports
  `dual_forge_publication_unverified`.

Editing `.ethos/release.toml` alone would therefore leave the repository unable
to prove any release. The comparison fields have to leave the result too: a field
that always reads `true` because there is nothing to compare would claim a
property the repository no longer has, which is the same defect in the other
direction.

One correction travels with this Change. `release-8-0-10` was archived with tasks
3.1 and 3.2 ticked for "both Forges". Only GitHub received the tag on
2026-12-16, and only GitHub carries the Release. The archived tasks are left as
written — an archive is history — and this Change and the ledger record what
happened: 8.0.10's publication is one-sided, and its `verify` read-back is owed
until this Change lands.

## Goals / Non-Goals

Goals:

- The repository declares one publication peer, and every surface that existed
  only to serve the second peer leaves with it.
- Publication verification reports success for a release that the declared peers
  published correctly, and fails closed on missing, incomplete or differing
  evidence.
- No check, projection or document keeps describing a Forge the repository does
  not use.
- 8.0.10's publication proof can be read back with the shipped verifier.

Non-Goals:

- Deleting the GitLab project itself. That is a remote act against another
  system, and it needs its own confirmation naming the project and what it
  holds.
- Changing the installation trust boundary. Installation still admits an archive
  through its signed checksum inventory; publication evidence is governance
  evidence and never installation authority.
- A second publication system, a Forge abstraction layer, or a configuration
  switch for a peer that does not exist.

## Decisions

### One declared peer

`.ethos/release.toml` declares GitHub and nothing else. `git.collect` refuses any
provider other than GitHub, and the `gitlab` and `both` publication commands go
with their adapter.

### Verification follows the declared peers

`evaluator.evaluate(tag, forges)` takes a mapping from peer id to that peer's
normalized evidence. It accepts one or more peers and refuses an empty set. Per
peer it keeps what it already checks: `_FORGE_FIELDS` completeness, signature
verified, CI revision and status, and the release's tag, commit, name, draft and
prerelease. Then:

- `verified` is true when at least one peer is present, no reasons were
  recorded, and every peer passed.
- When more than one peer is present, cross-peer equality is checked and its
  failure recorded as the reason `peer_payloads_differ`; with one peer that check
  does not run, because there is nothing to compare.

`schema_version` becomes 2: the result no longer carries `tag_object_equal`,
`commit_equal`, `tree_equal`, `assets_equal` and `trust_anchor_equal`, and a
consumer that read them would silently see a missing key instead of a wrong one.

`verification.verify` reads one Forge. Its signature drops `gitlab_*` and takes
`peer` (the declared peer id) plus that peer's git URL, API base, repository and
anchor, so a second peer joins by adding a branch, not by widening every
parameter list. `verify` therefore reports `verified` for v8.0.10 on GitHub and
records the truth about the GitLab it will never see again.

### Where a second peer would join

`.ethos/release.toml` gains a `[[publication.peers]]` entry and
`tools/release/publication/git.py` re-admits its provider; `verify` gains that
peer's inputs. Nothing in the evaluator needs to change: it already takes a set
and already compares peers when there is more than one. That is the declared
seam and no part of it is built now.

### What leaves

Deleted:

- `tools/release/publication/gitlab/` (the adapter, its credential kinds, glab
  login) and `tests/release/publication/gitlab/`.
- `tests/release/publication/test_both.py` and the `both` command.
- `.gitlab-ci.yml` and `.config/ci/peers/gitlab/pipeline.cue`.
- The `.gitlab-ci.yml` retained step and its digest entry in
  `.config/ci/retained-steps.toml` and `.config/ci/peers/retention.cue`.
- The gitlab runner entry in `.config/ci/runners.toml` and the gitlab runner
  tags in `.config/ci/graph/platforms.cue`.

Changed:

- `.ethos/release.toml`: peer list, and any `[protected_refs]` or profile entry
  that named the GitLab project.
- `.config/ci/graph/toolchains.cue`: `miseVersion` becomes a literal. It was
  derived from the GitLab mise image tag, and the literal must be the same
  version that image pinned so the toolchain does not move in the same change.
- `tools/ci/project.py`: the projection list loses `.gitlab-ci.yml`.
- `tools/quality/governance.py`: gitleaks runs for GitHub, not GitLab.
- `tools/quality/supply.py`: `IMAGE_SOURCES` loses the GitLab pipeline cue;
  `_cue_pins` reads the literal mise version and the linux python image.
- `tools/release/metadata.py`: the required-file list and the `.gitlab-ci.yml`
  assertions go. The tag-signature requirement they expressed is kept where
  publication happens: `tools/release/publication/github/publish.py` calls
  `tools.release.tag_signature.verify` before it publishes, and
  `metadata.check_governance_contract` still asserts that the publisher makes
  that call. What leaves is the separate GitLab `verify-release-tag` job; no
  hosted GitHub job re-verifies a tag signature on every push, and this document
  says so instead of implying one does.
- Documentation that describes dual-Forge publication or GitLab operations.
- `VERSION` 8.0.11 and the Changelog entry.

Kept: the GitHub adapter, the bundle, `predecessor`, the release trust anchors,
and every installation check. Installation authority is unrelated to how many
Forges carry the release.

## Verification against the declared peers

The evidence is the test suite and the read-back command, not this document:

- `tests/release/publication/test_proof.py` holds the evaluator contracts: one
  declared peer verifies, no declared peer is refused, differing peers are
  refused, and the result carries `schema_version` 2 without the five comparison
  fields.
- `tests/release/publication/test_commands.py` and `test_cli.py` hold the
  command surface: `bundle`, `github`, `verify` and `predecessor`, with no
  `gitlab` or `both`.
- `tests/quality` holds the projections and check policies. The declared peer
  list is asserted exactly (`tests/quality/repository/test_adoption.py`), so a
  GitLab peer that returned to `.ethos/release.toml` fails there. A stray file
  with no declaration behind it has no reader and no check; nothing refuses
  one.
- `python -m tools.release.publication verify --tag v8.0.10` after this Change
  lands is the read-back that proves the 8.0.10 publication.

## Risks / Trade-offs

- `verify` stops cross-checking two Forges. With one peer there is no second
  independent copy to disagree with; the signed bundle, the tag signature and the
  passed Verify run remain the evidence.
- GitLab pipeline history stops. Its last dev commit is `aefb072e`; nothing in
  this repository reads it.
- Re-adding a peer later costs one adapter and one branch in `verify`.
- The 8.0.10 release has no publication proof until this Change lands. It is
  recorded as owed, not as passed.

## Independent review

One read-only review of the whole Change, by a session that had not seen it,
returned sixteen findings. Answered in code:

- The design said `verify.yml` already ran the release-metadata and tag-signature
  checks. It does not; "What leaves" now names where the tag signature is
  actually verified, and says plainly that no hosted job re-checks it per push.
- `verify`'s described signature did not match the code, and the claim that a
  second peer would not widen the parameter list did not hold. Both corrected.
- The claim that `tests/quality` refuses a surviving GitLab surface was too
  broad; it is narrowed to the declared peer list.
- `AGENTS.md`, `release-and-change-policy.md`, the responsibilities ledger, the
  `toolchains.cue` comment and two module docstrings still described two Forges.
  Corrected.
- Two `IMAGE_PINS` regexes could only match the deleted `.gitlab-ci.yml`.
  Removed.
- `GITLAB_LOCKED_PYTHON` was defined and unused in two test modules. Removed.
- `tests/quality/repository/test_publication.py` passed `before=""` without
  declaring it and declared one value no case used. Fixed.
- `tests/release/publication/test_commands.py` now refuses any command other than
  the four, so a returning `gitlab` or `both` fails.
- `tests/release/publication/test_proof.py` now differs the peers in each of the
  five compared payload fields, not only in `commit_oid`.

Answered without a code change:

- `test_uv_contract_uses_native_version_admission_without_mutation` stands. Its
  subject is `.config/mise/uv.toml`'s `required-version`, which every `uv`
  invocation honours, the hosted `uv sync --locked` steps included; `uv tree` is
  only the harmless command it uses to exercise the refusal.
