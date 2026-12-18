# Proposal

## Why

A Codex conversation whose transcript carries provider-bound encrypted
`agent_message` tasks stops working on every provider except the one that
encrypted them. On replay, the selected upstream refuses the request with
`invalid_encrypted_content`; the proxy relays the refusal and the thread cannot
continue after a provider switch or while the issuing provider is unavailable.

The proxy cannot decrypt the ciphertext and cannot learn which provider issued
it, but the selected upstream is the authority on whether it can read the
content. The transcript already holds the ciphertext, so a degraded attempt
does not destroy it.

## What Changes

- The first upstream attempt of a request keeps every encrypted agent task's
  native envelope and exact ciphertext, unchanged from today.
- When the selected upstream explicitly refuses an encrypted agent task with
  `invalid_encrypted_content` before any downstream bytes are committed (an
  HTTP 400 response or a pre-commit stream error event), the proxy makes one
  more attempt with each encrypted agent task body replaced by the explicit
  omission marker. The routing header remains, and the marker, never the
  header alone, stands for the unreadable task. The proxy never decrypts or
  fabricates the task, and the local conversation history is untouched, so the
  degradation is reversible: on a provider that can read the ciphertext the
  first attempt succeeds.
- At most one degraded attempt is made per exchange. A second refusal is
  relayed without another request. A request with no encrypted agent task, or
  a refusal after downstream commitment, is relayed as today.
- The refusal class `provider_bound_encrypted_content` is recorded for both
  the HTTP and the pre-commit stream error paths, with a recovery counter and
  secret-free log events.
- DR-0002, the `provider-portable-responses` specification and the architecture
  document record the bounded degraded attempt and its reversibility.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `provider-portable-responses`: an encrypted agent task is preserved on the
  first attempt; a pre-commit `invalid_encrypted_content` refusal is retried
  once with the task body replaced by the explicit omission marker, and a
  second refusal is relayed unchanged.

## Impact

- Product code: the replay projection, the upstream exchange error path, the
  SSE stream relay and secret-free telemetry counters and logs.
- Documents: DR-0002, `openspec/specs/provider-portable-responses/spec.md` and
  `docs/architecture/authority-and-runtime-boundary.md`.
- No client configuration, Codex JSONL or SQLite state, provider routing,
  wire format or CLI is read or changed. No cross-provider decryption, issuer
  state or proxy cache is added.
- Out of scope: client-side compaction or rewrite, control-plane provider
  switch warnings, interoperable encrypted agent transport, and every other
  provider-bound content kind.
