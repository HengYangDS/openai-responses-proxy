---
subject: openai-responses-proxy:decision-0002-provider-portable-stateless-replay
role: decision
decision_id: DR-0002
decision_status: accepted
state: canonical
relations:
  part_of: README.md
---

# DR-0002: Keep Responses Replay Stateless and Provider-Portable

- Date: 2026-08-07
- Last amended: 2026-12-18

## Context

Third-party Responses providers do not share stored conversations, response or
item identifiers, encrypted reasoning state, or replay extensions. Reusing one
provider's continuation state after a route switch causes invalid requests and
can bind a client conversation to one upstream.

## Decision

Every outbound Responses request sets `store=false` and is rebuilt from one
closed provider-portable grammar. The projection removes provider-issued
response, conversation, cache, stored-item, search and replayed-reasoning
bindings while retaining portable dialogue and complete tool relationships.
Required encrypted agent messages are native control data, not removable
provider history: the first attempt preserves their original envelope and
ciphertext for the selected upstream. An upstream rejection cannot prove that
the visible routing header contains the task, so a retry never sends that
header alone: when the selected upstream explicitly refuses with
`invalid_encrypted_content` before any downstream bytes are committed, one
degraded attempt replaces each encrypted agent task body with the explicit
omission marker while its routing header remains, and a second refusal is
relayed without another attempt.
Unknown or structurally unproved replay material fails locally.
Current-turn `additional_tools` declarations and payload-free compaction
triggers are controls, not disposable replay history. Projection and shrinking
recovery retain them; a recovery that cannot retain them declines rather than
silently changing tool availability or compaction intent.

Recovery consumes only the already-projected representation or a strictly
smaller derivation of it. No recovery path restores an earlier provider-bound
request, reads client conversation storage, or claims to decrypt ciphertext.
Requests carrying encrypted agent messages cannot use shrinking recovery.

Every upstream receives the client's native agent delivery. The proxy offers no
plaintext delivery mode and neither reads nor repairs the client's tool
namespace or model agent version. Native compaction's empty `additional_tools`
list is a valid explicit control and must remain empty rather than be removed or
rejected.

## Alternatives Rejected

- **Reuse provider-stored continuation state:** rejected because opaque response,
  item and reasoning bindings have no shared cross-provider meaning.
- **Drop encrypted delegation or retry only its routing header:** rejected
  because an accepted envelope does not prove delivery of the required task.
  The degraded attempt is not a header-only retry: it carries the explicit
  omission marker, and the routing header never stands alone.
- **Guess the meaning of unknown replay extensions:** rejected because that
  can silently alter dialogue or sever tool-call relationships.

## Consequences and Boundary

A portable conversation can switch among admitted providers without server-side state.
Continuity depends on client-replayed portable dialogue rather than a provider
store. The proxy may reject an input that lacks a proved portable meaning
instead of guessing or silently dropping a required tool relationship.
Encrypted delegation requires an upstream able to interpret its native control
payload; cross-provider decryption is not guaranteed. A visible message envelope
is not proof that its task body survived transport. An upstream that explicitly
refuses the ciphertext before commitment receives one degraded attempt carrying
the explicit omission marker in place of the task body. The conversation record
is untouched, so the degradation is reversible: on an upstream that can
interpret the payload the first attempt succeeds and full fidelity returns.

This also preserves route mobility: switching Provider Accounts does not depend
on another provider's stored response or opaque item identifier. This mobility
claim covers encrypted native delegation only as an explicit omission after an
upstream refusal, not as transport of the task body. Provider-specific recovery consumes
the same portable owner or a strictly smaller derivation; it cannot become a
parallel replay implementation.

## Evidence and Revisit

The [provider-portable Responses specification](../../openspec/specs/provider-portable-responses/spec.md)
owns the admitted replay and control semantics. Its scenarios describe required
behavior, not universal provider interoperability or present delivery evidence.

Revisit when native control-message semantics change, or when the ecosystem
provides a documented interoperable encrypted transport. Require a real
sender-to-recipient content witness, not merely accepted JSON or a healthy listener.

A 2026-11-27 amendment let one route forward stateless requests unchanged
(release 7.0.1), on a measurement that DMXAPI's model reasoned only on an
unchanged Codex request. That measurement compared request shapes at different
times. The owner withdrew the amendment the same day in release 7.0.2: an
alternating measurement gave no reasoning on any path, the provider's own
endpoint included, so unchanged forwarding had no measured benefit. Both
measurements are summarized in the `dmxapi-pass-through` Change. Revisit
unchanged forwarding only with a measurement that alternates request shapes
within one period in which at least the provider's own endpoint reasons.

A second 2026-11-27 amendment (release 8.0.0) withdrew plaintext agent delivery.
UCloud, the only upstream that used it, delivered Codex's native encrypted
collaboration message in a measurement the same day, so every upstream now
receives native delivery. The `provider-agnostic-addressing` Change records the
measurement.

A 2026-12-18 amendment (the `encrypted-agent-degradation` Change) added the
bounded degraded attempt. A thread whose transcript carried encrypted agent
tasks could not continue on any provider that could not decrypt them, because
the refusal was relayed and the thread stopped. The selected upstream is the
authority on whether it can read provider-bound content: the first attempt
sends the ciphertext unchanged, and an explicit pre-commit
`invalid_encrypted_content` refusal admits exactly one attempt with the explicit
omission marker. The transcript keeps the ciphertext, so returning to an
issuing provider restores full fidelity.
