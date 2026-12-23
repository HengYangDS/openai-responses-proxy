# Proposal

## Why

Proxy 8.0.12 rejects two historical `developer` messages whose only content is
one valid empty `input_text` block. The resumed weekly check therefore fails
before its request reaches the provider.

## What Changes

- Treat exactly one valid empty `input_text` block on a `developer` message as a non-semantic history placeholder and omit it from the outbound projection.
- Preserve real developer content and all existing rejection behavior for user, system, malformed, mixed, and all-empty requests.
- Add focused offline regression tests and update the provider-portable behavior contract.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `provider-portable-responses`: permit one exact empty developer placeholder while preserving fail-closed behavior for all other empty dialogue shapes.

## Impact

The change affects the replay projection, its semantic message adapter, its tests, and the provider-portable specification. The existing oversized input module is split at the message/sequence ownership boundary so each Python module stays within the repository code-size contract. It does not alter Codex history, the installed proxy, client configuration, credentials, release assets, or the running service.
