# Design

## Context

The review of 2026-12-27 named four deepening candidates, all approved for
implementation. Each moves behavior to the module that owns the concept and
shrinks the interface callers must learn. Behavior, wire output, log lines
and user-visible messages stay unchanged.

## Goals / Non-Goals

**Goals:** one owner per concept in the four seams; fewer parameters and
callbacks at each interface; tests cross the same interface as callers.

**Non-Goals:** any change to relay, recovery, manifest or handoff behavior;
new capabilities or spec deltas; a glossary or decision record beyond this
Change.

## Decisions

### D1. One Change for all four deepenings

The four candidates touch disjoint seams except candidates 1 and 4, which
share `relay/exchange.py` and `relay/sse.py`. One Change keeps the relay
seam coherent and lets one proof cover it.

### D2. `sse.relay` takes the exchange, not five callbacks

`relay/stream_exchange.py` defines the `StreamExchange` protocol the relay
accepts (`handler`, `request_id`, `deadline`, `can_reopen`, `upstream`,
`log`, `prepare_provider_bound_degradation`, `apply_provider_bound_degradation`,
`input_variant_accepted`, `provider_bound_accepted`, `send_stream_headers`,
`relay_degraded_http_error`) and the `stream_recovery(exchange)` step builder
that derives reopen, degradation, accepted recording and the degraded-reopen
HTTP-error relay from the exchange. `sse.relay(exchange, response)` uses that
builder; the five callbacks and the ten-argument signature are gone. The real
`Exchange` gains `can_reopen`, `send_stream_headers(response)` and
`relay_degraded_http_error(error)`; `downstream.Exchange` declares them.
`downstream.relay_sse` keeps its signature and the post-result decisions.

### D3. Recovery attempt state lives in `RecoverySession`

`relay/recovery.py` defines `RecoverySession` holding the attempt body,
input dependencies, prompt-cache-key flag, stage counter, metrics, used flags
and the prepared provider-bound body. Its methods own the bounded recovery
decisions and accepted/exhausted records; each takes the exchange's `log`
callable. The stage and slot limits live in `recovery.py` and `exchange.py`
reads them there at call time. `Exchange` holds a non-optional
`recovery: RecoverySession` and keeps thin delegating methods for the
downstream protocol.

### D4. One payload manifest verifier in `serving/payload_manifest.py`

`load(root, *, require_receipt_file)` parses and verifies a manifest and
raises `ManifestError(kind, detail)` for the first failure; `kind` is a closed
set of literals. `lifecycle.projection.verify_payload_manifest` maps each kind
to its existing message and `(False, message)`; `serving.identity` maps each
kind to its existing `ValueError` message. File digests are checked against
`root`; the serving set must equal the file set, satisfy
`REQUIRED_RUNTIME_FILES` and `is_runtime_file`, and match the aggregate.
`freeze_loaded_payload` now checks the same current-schema manifest as
`committed_payload`, so a manifest missing its schema, files or serving set
is refused rather than partially read.

### D5. One controller-side handoff request in `handoff_request.py`

`lifecycle/deployment/handoff_request.py` defines
`request_settled(ctx, expected, *, source_listener, source_runtime,
runtime_reader, timeout_seconds, validate=None)`: it performs
`handoff.request` and, on any failure of the request or of `validate`, calls
`handoff.resolve_after_controller_failure`, catching `OSError` and
`RuntimeError` as unknown. It returns `HandoffSettlement(acknowledged,
recovered_runtime, failure, unresolved)`. `apply.request_handoff` passes
`_successor_runtime` as `validate`; `apply.request_handoff` and
`control.reload` branch on the settlement and raise their own errors and
messages. The handler is declared as the `handoff-outcome` catch-all boundary
in `.config/checks/responsibilities/policy.toml`.

## Risks / Trade-offs

- [test call sites change] → the existing 660-test suite runs on every step;
  tests only switch construction to the new interface, assertions stay.
- [message drift between the two manifest verifiers] → projection's success
  and failure strings and identity's `ValueError` strings stay as they are,
  mapped by kind.
- [a widened resolver catch in apply] → the resolver now treats any
  `RuntimeError` as unknown; the resolver raises only `OSError` and
  `InstallError`, and `InstallError` is a `RuntimeError`.
- [a stricter freeze of an older manifest] → a manifest without the current
  schema or file set is refused; production manifests carry both, and the
  identity fixture now carries them too.
- [a new module file under the size hook] → `stream_exchange.py` and
  `handoff_request.py` keep `sse.py` and `handoff.py` under the code-size
  limit; both new files are small and named for their concept.

## Review

One independent review of the whole Change, by a fresh session that had not seen
it, answered with no Important finding and six Minor, each answered:

1. Projection's failure strings drifted from base for three malformed manifests.
   `serving/payload_manifest.py` now raises `schema` for a non-object JSON
   manifest, `digest_format` for a non-string `files` entry, and a new `path`
   kind carrying base's canonical-path message; the file loop, the serving file
   set comparison and the length checks follow base's order and rules again.
   `lifecycle/projection.py` and `serving/identity.py` map `path`; three
   malformed cases are added to `tests/lifecycle/test_integrity.py`.
2. `PayloadManifest.serving_files` had no reader; the field is dropped.
3. `relay/responses.py` reached `RecoverySession` through `exchange`'s
   `recovery_state` alias; it now imports `relay.recovery` directly.
4. The proposal named `lifecycle/deployment/handoff.py` for `request_settled`;
   corrected to `lifecycle/deployment/handoff_request.py`.
5. The degraded-reopen HTTP-error relay had no test of its log events;
   `tests/relay/sse/test_provider_bound_recovery.py` now asserts
   `sse_degraded_reopen_http_error` over the proxy and the unreadable-body
   branch of `Exchange.relay_degraded_http_error`.
6. `tests/relay/sse/test_framing.py` lost its query-redaction assertion; the
   handler path carries the query again.

Checked and correct: relay, recovery, manifest and handoff behaviour matches
base condition for condition; D1–D5 and the task statuses match the code; the
`handoff-outcome` boundary matches its one `noqa` marker.
