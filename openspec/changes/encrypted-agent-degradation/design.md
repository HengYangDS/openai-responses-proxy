# Design

This design belongs to [proposal](proposal.md) and the delta in
[specs/provider-portable-responses/spec.md](specs/provider-portable-responses/spec.md).

## Context

- Codex stores encrypted `agent_message` tasks in the conversation transcript.
  On replay the proxy keeps their native envelope and exact ciphertext for the
  selected upstream. An upstream that cannot read the ciphertext refuses the
  request with `invalid_encrypted_content`, and the proxy relays that refusal
  (DR-0002, accepted 2026-08-07, amended 2026-11-27).
- In the observed incident the refusal arrived as a stream `error` event after
  HTTP 200 (`code=invalid_encrypted_content`, `sse_terminal terminal=error
  events=2`), not as an HTTP 400 response. The SSE path today emits that event
  immediately and never records the `provider_bound_encrypted_content`
  classification.
- The proxy has no key, no issuer identity and no state across requests. It
  cannot know which provider can read a ciphertext before sending it. The
  selected upstream is the authority on that question.
- Optional encrypted reasoning and content blocks are already dropped on
  replay with the explicit omission marker `OPAQUE_CONTENT_MARKER`. Required
  agent tasks are the one provider-bound kind whose unreadability kills the
  thread.

## Goals / Non-Goals

**Goals:** a thread whose transcript carries encrypted agent tasks continues on
an upstream that refuses them explicitly before commitment; the first attempt
always sends the ciphertext unchanged; a degraded attempt is explicit (omission
marker), bounded (one per exchange), reversible (transcript untouched) and
observable (classification, counter, log); the same rule holds for HTTP and
stream refusals; the behavior is general across providers and future
provider-bound refusal codes only through the one declared refusal shape.

**Non-Goals:** no decryption, no fabricated task text, no routing header
treated as the task body, no issuer lookup or routing change, no proxy-side
cache or state, no change to Codex JSONL, SQLite or client configuration, no
change to any other provider-bound content kind, no change to live response
content, no second degraded attempt, and no degraded attempt after any
downstream byte is written. The change is not breaking.

## General rule

The selected upstream is the authority on whether it can read provider-bound
content. From that rule:

1. Live response: the current turn's bytes are preserved unchanged.
2. Replay, first attempt: required provider-bound control data is sent
   unchanged; the proxy does not guess readability and keeps no issuer state.
3. On an explicit pre-commit refusal, one degraded attempt replaces each
   unreadable task body with the explicit omission marker; the routing header
   stays, and the header never stands alone as the task.
4. The transcript is untouched, so the degradation is reversible: on the
   issuing provider the first attempt succeeds and full fidelity returns.

Where other layers belong: Codex, the transcript owner, is the only layer that
can remove the binding permanently (for example a one-time compaction or fork)
and the natural place to surface the error; a control plane such as aigw knows
the provider switch but not the transcript; an interoperable encrypted agent
transport is DR-0002's revisit condition. None of these is built here.

## Decisions

### D1. The refusal is recognised by its declared error shape

An upstream refusal is the classified error HTTP 400 with
`type=invalid_request_error` and `code=invalid_encrypted_content` (the
existing `provider_bound_encrypted_content` classification), or a stream event
carrying that code. For the stream, both a top-level `error` event whose
`stream_error_code` is `invalid_encrypted_content` and a `response.failed`
event carrying the same code qualify. The refusal is pre-commit only while no
downstream byte has been written.

### D2. Degraded projection adds the marker whenever ciphertext is removed

`sanitize_responses_body(raw, *, degrade_encrypted_agents: bool = False)`. With
the flag, an encrypted agent message is projected to the same plaintext
envelope form as the existing no-ciphertext branch: `type=message`,
`role=assistant`, the same `phase`, and content made of the routing header
line, any retained visible text, and `OPAQUE_CONTENT_MARKER` as the final
line. The marker is emitted whenever ciphertext was removed, even when header
or visible text exists; today's `project_assistant_text` adds the marker only
when no text remains, which would leave the header alone. Ciphertext blocks
are omitted and counted in `encrypted_blocks`, the marker in
`omission_markers`, and the item in `changed_items`. The header fields stay.
With the default flag the projection is byte-for-byte today's behavior, and a
second degraded projection yields the same body. Validation is unchanged: a
missing, empty or malformed ciphertext is still rejected locally with
`invalid_encrypted_content` and never degraded.

### D3. One degraded attempt per exchange, derived from the current attempt

`Exchange` carries `used_provider_bound_degradation`. The degraded body is a
re-projection of the current `attempt_body` with the flag, not of the raw
original request, so recovery still consumes only the already-projected
representation or a strictly smaller derivation (DR-0002). The retried request
uses the same URL and headers; only the body differs. If the degraded attempt
is refused or fails, its outcome is relayed like any other upstream outcome;
there is no second retry. If the request carries no encrypted agent task, the
refusal is relayed unchanged.

### D4. The SSE error path holds the pre-commit refusal

`relay/sse.py` holds a pre-commit refusal event the way it already holds the
retryable `response.failed`: while nothing has been written downstream, the
event is not emitted, and `relay()` reports a pre-commit provider-bound
refusal. Once any event is written, the error is relayed as today. The
classification `provider_bound_encrypted_content` is recorded on the stream
path too, where it is missing today.

### D5. Telemetry is secret-free and shared

One classification `provider_bound_encrypted_content` counts each refusal on
both paths. A new counter `provider_bound_content_recovery_attempts` counts
each degraded attempt. Two operational log events record the recovery
(`provider_bound_content_recovery` with `omission_markers=<n>` and
`bytes=<a>-><b>`, and `provider_bound_content_recovery_accepted`); neither
carries ciphertext or message text.

## Alternatives considered

- Keep DR-0002 and relay the refusal (only improve telemetry): rejected by the
  owner; the thread stays unusable after a provider switch.
- Route back to the issuing provider or track issuer state: rejected; the
  proxy is stateless, the ciphertext names no issuer, and the issuing provider
  may be unavailable.
- Strip encrypted agent content from the live response before Codex stores
  it: rejected; the current turn's collaboration needs those bytes and the
  live response must stay unchanged.
- Retry with only the routing header (no marker): rejected; a header is not
  the task body and would present a degraded task as complete.
- A bounded process-local negative cache keyed by (upstream origin,
  ciphertext digest): not built; it adds state and a stale hit would cost
  fidelity. It can sit before the first attempt if the per-turn probe cost is
  measured and matters.

## Risks / Trade-offs

- The degraded attempt omits the task body, so the upstream sees an explicit
  gap where the encrypted task was. That is the intended trade: an explicit
  omission in a continuing thread instead of a dead thread. The marker text
  states the omission.
- One extra upstream request is spent on a provider that refuses the
  ciphertext, once per turn. A repeated turn pays it again because the proxy
  keeps no cache (above).
- Recognising only the declared refusal shape means a provider with a
  different error code gets today's relay, not degradation. The classification
  is the single place to extend when another declared code appears.

## Rollback, evidence and boundaries

- Rollback: revert the change's commits. The default projection is unchanged,
  so no stored data or external state needs migration.
- Boundaries: the proxy owns only its outbound request. It does not read or
  change client configuration or the conversation record; a visible routing
  header is never accepted as the task body.
- Evidence: repository tests cover projection, the HTTP refusal, the stream
  refusal, the no-second-retry bound, the no-encrypted-content case and the
  post-commit case.
