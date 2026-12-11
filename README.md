# OpenAI Responses Proxy

A local compatibility proxy for third-party OpenAI Responses APIs. It preserves
tool calls and Codex's native collaboration messages, adapts streaming and
replay for continued agent work, and owns its native service lifecycle. Clients are qualified by actual Responses journeys and their native
runtime contract.

Licensed under [MIT](LICENSE). Forge coordinates and publication actors are
deployment context, not product identity.

It keeps Codex traffic provider-portable without editing conversation JSONL,
SQLite state, history, stored items, or model metadata.

```mermaid
flowchart LR
    C["Codex / Hermes / Responses SDK"] --> P["OpenAI Responses Proxy"]
    P --> U["The Responses upstream that the request path names"]
```

## Product boundary

| Owner                  | Responsibility                                                                              |
| ---------------------- | ------------------------------------------------------------------------------------------- |
| Client                 | Conversations, tools, and per-conversation model selection                                  |
| Client control plane   | Credentials, provider selection, and client configuration                                   |
| OpenAI Responses Proxy | Responses normalization, replay portability, bounded recovery, and native service lifecycle |
| Provider               | Model execution, quotas, and upstream availability                                          |

The proxy does not configure or restart clients. A client control plane does
not manage the proxy process. Each product is installed and verified independently.
"OpenAI-compatible" alone is not an admission contract: Chat Completions,
Embeddings, and other OpenAI API families are outside this product's current
scope. Another Responses client is supported only after its request, replay,
streaming, error, and installed-client journeys pass the same conformance bar.

## Requirements

End users need only:

- the native release asset for their platform, one of the
  [supported platforms](docs/governance/release-and-change-policy.md#supported-platforms);
- the release trust anchor supplied by their organization;
- a third-party Responses endpoint configured by their client control plane.

Python, a source checkout, Git, and Forge credentials are not runtime
requirements.

Linux installation requires a reachable systemd user manager. A container without
that user session is not a supported service host. Installation reports
`native_service_unavailable` and rolls back its payload and command projection;
it does not start a session-only background process or require payload recovery.
Enable the user service environment before retrying. If the service manager is
unreachable, `status` reports the service as `unknown`, not proven absent.

Boot-time startup and continued operation after logout depend on the host's
[systemd user lingering policy](https://man.archlinux.org/man/loginctl.1.en).
The host administrator owns that user-wide policy. Proxy installs only its own
user service; it does not change lingering or request administrative credentials.

On macOS, the watchdog's launch agent admits the Aqua and Background sessions.
Installation requires a reachable user domain and does not create a login
session. With a GUI login, the watchdog is registered in that login's domain,
and launchd restores it at each later GUI login, including after a restart.
Without one, it runs in the user domain with a Background session, which launchd
does not restore after a restart; `status` then reports `stopped`, and `reload`
starts it again. An owned predecessor registration is replaced
only after the exact watchdog generation exits; unknown or competing
registrations are preserved.

## Install

```bash
openai-responses-proxy install \
  --asset "$HOME/Downloads/openai-responses-proxy-<version>-macos-arm64.tar.gz" \
  --trust-anchor ~/Downloads/openai-responses-proxy-allowed-signers
```

Replace `<version>` with the release version you downloaded. Download that
platform archive together with `SHA256SUMS` and `SHA256SUMS.sig` from either
official release plane. Keep the matching platform manifest—such as
`openai-responses-proxy-macos-arm64.manifest.json`—in the same directory.
`--asset` names the local archive. `--trust-anchor` names the SSH
`allowed_signers` file distributed by the organization or release owner through
a separate trusted channel. It is the release-asset anchor, the value of
`OPENAI_RESPONSES_PROXY_RELEASE_ASSET_TRUST`; the tag anchor that verifies a
release tag is a different file and this command does not read it. The installer
requires the complete release set and verifies the signed checksum before
changing the service.

Use `--port` only when the default listener port `8792` conflicts with another
local service:

```bash
openai-responses-proxy install \
  --asset "$HOME/Downloads/openai-responses-proxy-<version>-macos-arm64.tar.gz" \
  --trust-anchor ~/Downloads/openai-responses-proxy-allowed-signers \
  --port 8801
```

Installation verifies the selected native bundle, commits it inside a rollback
transaction, and prewarms the exact installed executable before handoff. Use
`--timeout-seconds` only when a cold native executable needs more than the
default 30 seconds; it accepts at most 3600. Installation also projects `openai-responses-proxy` into the
current user's platform command directory as a native link. It does not create
a wrapper or edit a shell profile. The installed-state record retains that
exact path so status, rollback, and uninstall do not depend on a later shell's
environment. Installation never downloads dependencies or reads provider
credentials.

### Upgrade eligibility

In-place upgrade and rollback use immutable payload generations selected by
one durable selector. An installation without that selector is not an upgrade
predecessor. Use its existing uninstaller to remove the service and owned
payload, then install the verified release into a fresh target. Inspect any
reported residue before removing it; unknown files are never migration input.
Provider credentials and client configuration remain outside this lifecycle.

A generation of an earlier payload shape is not an upgrade predecessor either.
8.0.0 removed `providers.toml` from the payload, so it refuses an installation
of 7.0.2 or earlier and changes nothing: remove that installation with its own
`uninstall --purge`, then install the new release into the fresh target.

## Configure a client route

A client's base URL names its upstream after the listener address:
`http://127.0.0.1:8792/<scheme>/<authority>/<base path>`. The proxy sends the
request to that upstream with the client's own credential, and a new upstream
needs no proxy release:

| Upstream base URL                        | Base URL through the proxy                                   |
| ---------------------------------------- | ------------------------------------------------------------ |
| `https://api.example.com/v1`             | `http://127.0.0.1:8792/https/api.example.com/v1`             |
| `https://gateway.example:8443/openai/v1` | `http://127.0.0.1:8792/https/gateway.example:8443/openai/v1` |
| `http://127.0.0.1:9000/v1`               | `http://127.0.0.1:8792/http/127.0.0.1:9000/v1`               |

Configure these URLs in the client control plane, using that client's native
configuration grammar. The proxy has no package or configuration dependency on
that client, and it stores no upstream.

## Operate

```bash
# Human-readable state
openai-responses-proxy status

# Stable machine contract
openai-responses-proxy status --json

# Read-only diagnosis
openai-responses-proxy doctor

# Hand off and rebind native supervision; start a stopped installation
openai-responses-proxy reload

# Converge on the exact active release or verified retained predecessor
openai-responses-proxy rollback --to-release <exact-version>

# Resolve an interrupted payload transaction; idle recovery is a successful no-op
openai-responses-proxy recover

# Remove native supervision; preserve the verified payload
openai-responses-proxy uninstall

# Remove supervision and manifest-owned payload files
openai-responses-proxy uninstall --purge
```

Lifecycle JSON uses one explicit `state` discriminator. Every successful result
also carries `next`, the one safe follow-up command that the human output shows
under Next, or `null` when nothing follows; a failure carries it as `error.next`.
`install` returns
`unchanged` when the signed artifact exactly matches the healthy active
installation; it neither replaces files nor restarts the listener. The same
version with different artifact bytes is not the same installation. When that
artifact's verified installation lacks native supervision, for example after
`uninstall` preserved the payload, `install` restores the command and native
supervision without replacing payload files and returns `installed` after the
serving listener is proved.
`status` reports `stopped` when a verified installation keeps its owned
supervisor declaration but neither the supervisor nor a listener runs, for
example after a restart, and names `reload` as the next action. `reload`
returns `reloaded` after a same-payload handoff that also binds native
supervision to the lifecycle control executable, as an upgrade does, and
`started` after it binds that stopped installation's native supervisor and
proves the serving listener. It refuses before any change when the owned
supervisor declaration does not bind that executable. `status` reports the
service as `outdated` when a running supervisor's owned definition differs from
the installed release's rendering, for example an edited launch agent. With a
serving listener, `doctor` names `reload` when native supervision is declared
but not running or outdated, `install --help` when it is absent, and
`status --json` when it is unknown. Without a verified runtime, `doctor` names `reload` only for a
`stopped` installation, `install --help` when native supervision is absent, and
otherwise `status --json`.
`rollback` returns
`unchanged` when the requested release is already the proven active
installation, `unavailable` when no verified predecessor exists, and
`rolled_back` only after the requested predecessor is the proven accepting
installation. It refuses before any change when no runtime answers on the
installed port; start a `stopped` installation with `reload` first. `recover` returns
`not_required` when no transaction exists, `closed` when an unmutated prepared
transaction is discarded, `finalized` when the committed candidate is already
the proven live installation, `rolled_back` when the exact prior state is
restored, and `purged` when interrupted removal finishes. `uninstall` and
`uninstall --purge` return `not_installed` with exit
status zero only when no owned service, listener, command, payload, or
transaction exists. Existing but unverifiable state is never treated as
absence and remains unchanged for diagnosis.

Before deleting payload files, purge records their exact paths and digests in
the existing transaction journal. An interrupted purge resumes through
`recover` or `uninstall --purge`; it does not depend on files already removed.
Unknown content and changed replacements are preserved and reported, including
empty directories. Remove or relocate that content deliberately, then retry.
During recovery, use a separate verified release executable if the installed
command has already been removed.

A successful upgrade retains exactly one predecessor in the immutable
generation store. One atomic selector under the stable control root is the
sole authority for both the active generation and that predecessor; installed
state and the user command remain stable control surfaces outside either
generation. The selector chooses the serving payload; the user command stays
on the newest verified selected release, so an explicit serving rollback cannot
downgrade `status`, `doctor`, `recover`, `rollback`, or the next installer.
Native supervision remains bound to the serving generation. Finalization is
idempotent across interruption, and the
transaction owns temporary bootstrap evidence, selector reconciliation,
cleanup, and recovery until it closes. `status` therefore reports rollback as
`deferred` while a transaction is active instead of treating its intermediate
state as an independent rollback authority. Upgrade, rollback and reload use
the same handoff, and no other transition exists: the running listener
transfers listener ownership while continuing to admit new requests and lets
already accepted requests finish. The previous listener keeps serving them
until they end or reach the configured upstream timeout, at most 900 seconds,
and the command returns after it exits. A runtime that does not advertise both
`selected-generation-handoff` and `admission-preserving-handoff` is refused
before any change; remove it with its own release, then install this one.

Expected failures are concise and actionable. Human mode does not emit a
traceback, warning dump, serialized object, credential, request body, or private
path. Automation should use `--json` where the command supports it.

## Compatibility behavior

Every request is projected to a provider-portable Responses grammar before it
leaves the loopback listener.

| Concern                  | Behavior                                                                                                    |
| ------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Storage                  | Sends `store=false`; continuity comes from replayed dialogue and complete tool relationships                |
| Provider IDs             | Removes response, conversation, cache, stored-item, and provider-issued item bindings                       |
| Encrypted replay         | Removes reasoning history; preserves required native agent payloads without claiming decryption             |
| Agent delivery           | Forwards Codex's native collaboration messages as the client sent them                                      |
| Tool replay              | Keeps complete function/custom-tool call pairs; rejects unsafe structure locally                            |
| Empty upstream response  | Returns a retryable local `503` instead of committing false success                                         |
| Upstream `429`           | Relays the first response and applies a bounded cooldown to that upstream origin                            |
| Exhausted upstream `503` | Relays the original error; subsequent turns briefly cool only that upstream origin before probing again     |
| `response_failed`        | Uses strictly shrinking, pair-safe recovery; one final dialogue-only attempt is bounded                     |
| Invalid `input` union    | Uses one smaller current-dialogue fallback, then stops                                                      |
| Lost upstream connection | Retries only a request that was never completely sent; otherwise returns one `502 upstream_outcome_unknown` |
| Exchange deadline        | Header acquisition, recovery waits, error/JSON reads and SSE reconnects share one total budget              |

The proxy never rewrites conversation storage to obtain portability.

An expired exchange returns `504 upstream_deadline_exceeded` before commitment.
Already-delivered SSE content is preserved; the connection closes without
replaying the request or inventing completion. Both JSON and HTTP error bodies
are limited to 8 MiB. A malformed or unreadable error body returns a structured
local failure rather than forwarding a partial upstream response.
HTTP headers and chunk framing cannot extend the budget by continually sending
small fragments. TCP connection setup, the TLS handshake and request writes use
only the remaining budget. Native DNS resolution runs on at most four resolver
threads, and an exchange waits for it only within its budget. Every write to
the client also spends that budget, so a client that stops reading is cut off
at the deadline and releases the upstream connection and its admission slot.
Sequential exchanges to one upstream address reuse a keep-alive connection
while it has been idle for at most 30 seconds. The listener closes an older idle
connection within about a second, whether or not another request follows, and
keeps at most 8 idle connections per address and 32 in all; beyond 32 it closes
the least recently released one. A request is sent again only when the previous
attempt did not deliver it completely. Once the complete request was sent, a
lost connection, or a stream that ends before content without
`response.failed`, returns `502 upstream_outcome_unknown`, because the upstream
may have accepted the request.
The upstream budget starts after local request projection; client-body
reception has its own finite budget.

Codex's native collaboration messages reach every upstream as the client sent
them; an encrypted message remains subject to its original provider's
decryption support. An empty current-turn tool catalog remains an explicit
control, including during native compaction.

## Request boundary

Only these exact requests are admitted, where `<upstream>` is
`<scheme>/<authority>/<base path>`:

```text
POST /<upstream>/responses
GET  /<upstream>/models
```

Responses requests receive portable projection and bounded recovery. Model
catalog success and HTTP errors are relayed once without Responses-specific
transformations. A relayed error, stream or catalog carries the upstream's
`Server` and `Date` once each, and the proxy adds `Date` only when the upstream
sent none; a response that the proxy writes itself, a validated non-stream
Responses body included, carries the proxy's own. Fields that belong to one
connection, every field that `Connection` names included, are not passed on in
either direction, and a catalog answered with 204 or 304 is relayed without a
body. Catalog headers, body reads and downstream writes share a
30-second deadline and an 8 MiB body limit, independent of inference. Expired
headers return HTTP 504 `catalog_deadline_exceeded`; a failure after commitment
keeps the admitted prefix and closes without replay or a successful terminator.
Local failures close the connection and allow one separate catalog-timeout
budget to deliver their bounded error, even when upstream time has expired.
The scheme is `https`, or `http` for a loopback host only; the authority has
no user information and at most a valid port. The proxy writes each authority
in one canonical form: a lower-case host, a decimal port without leading zeros,
no port when it is empty or the scheme's default, and an IPv6 literal in the
form of RFC 5952. So two spellings of one upstream share its cooldown,
connections and log name. Port 0, zone identifiers, IPvFuture, a host whose last
label is numeric unless it is four decimal octets (such as `127.1` or
`api.example.123`), and a host name that is not one fully qualified DNS name
without a trailing dot are refused. Encoded path material, dot
segments, duplicate separators, absolute targets, fragments, and unrelated
endpoints are rejected before remote I/O with HTTP 404
`upstream_route_invalid`, and a method that the named resource does not take
with HTTP 404 `upstream_route_method_not_allowed`. The request path alone names
the upstream; headers, bodies, and query parameters cannot select another host.
The proxy never follows an upstream redirect: the client receives the redirect
response itself, and its credential is sent only to the named upstream. Data
requests and the lifecycle control request (`/control/handoff`) are accepted
only from a loopback client whose `Host` is a loopback address and that sends
no `Origin` and no Fetch Metadata (`Sec-Fetch-Site`, `Sec-Fetch-Mode`, `Sec-Fetch-Dest`). Browsers send these headers, a top-level navigation
included, so a web page can neither relay through the proxy nor start a
handoff. A refused data request receives HTTP 403 with the JSON error envelope
and the code `local_client_required`; a refused handoff receives the standard
library's HTTP 403 error page. Because any web page can cause these refusals,
the proxy counts each data-request refusal but logs at most one line a minute
for them, and they never replace the last failure in `status --json`. The
[threat model](docs/architecture/threat-model.md) lists the remaining
accepted risks.

Each Responses body requires one ASCII decimal `Content-Length` and must
finish within 30 seconds without exceeding 64 MiB. The body deadline starts
after header parsing, does not renew with partial progress and is independent
of inference or streaming. Over-limit bodies receive HTTP 413; expired bodies
receive HTTP 408, both with `request_body_rejected` and a fixed reason before
upstream I/O. Rejection closes the connection without exposing body content.
Header-reception and downstream-write deadlines are not established by this
body-admission contract.

For a fresh installation, choose alternate budgets with
`OPENAI_RESPONSES_PROXY_REQUEST_BODY_MAX_BYTES` (4096–268435456 bytes) and
`OPENAI_RESPONSES_PROXY_REQUEST_BODY_TIMEOUT` (0.001–300 seconds) in the
installer's environment. Its native configuration owns the persisted values;
upgrades retain them instead of taking a later shell's environment.

Catalog settings follow the same persisted ownership:
`OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT` (0.001–300 seconds) and
`OPENAI_RESPONSES_PROXY_CATALOG_MAX_BYTES` (4096–67108864 bytes). Catalog bounds
do not establish inbound header deadlines.

SSE limits each event and the held pre-content prelude to 64 MiB, independently
of stream duration or total delivered bytes. A fresh installation may select
`OPENAI_RESPONSES_PROXY_SSE_BUFFER_MAX_BYTES` (4096–268435456 bytes); upgrades
retain that value. An exceeded budget returns `stream_buffer_limit` before
commitment, or closes an already committed response without replay or a
successful terminator. Valid events and live ciphertext keep their bytes.

## Runtime evidence

`status --json` reports secret-free local evidence:

- installed release, payload integrity, and command discoverability;
- native service and exact listener identity;
- transaction state;
- the handoff state, with `accepting` true and `draining` false, the two
  constants that handoff protocol 2 names;
- bounded reliability counters and classified failures.

It does not report prompts, tokens, headers, request bodies, upstream payloads,
or conversation content.

## Troubleshooting

| Symptom                            | First action                                   | Interpretation                                                                |
| ---------------------------------- | ---------------------------------------------- | ----------------------------------------------------------------------------- |
| Replay or encrypted-item rejection | `openai-responses-proxy doctor`                | Confirm local payload and listener integrity before changing the client route |
| Error after provider switch        | Check the client control plane                 | A direct provider URL bypasses proxy portability                              |
| Local `503`                        | `openai-responses-proxy status --json`         | Read the failure class: empty or truncated upstream output, or its cooldown   |
| Local or upstream `429`            | Inspect `Retry-After` and provider state       | Cooldown is per upstream origin; the proxy imposes no global request queue    |
| Route change not observed          | Reload the client through its normal lifecycle | The proxy does not restart or mutate clients                                  |

## Development

Development uses the repository-owned Python environments and locked supply
chain. These commands are DX, not product UX:

```bash
mise install --locked
mise run bootstrap
mise run check
```

The tasks in `.config/mise/config.toml` select the locked Python installation and this
worktree's `.venv`; Nox owns isolated `.nox/<session>` verification environments.
Use `mise run quick` while editing. `check` runs repository governance, then
strict quality and coverage on the lowest supported Python, which with one
supported minor is the whole local behavior run; for a Change, the ETHOS full
proof stands in for it.
`mise run release` verifies a native release asset; `mise run native` also
exercises real host services and requires an authorized test host.

See [CONTRIBUTING](CONTRIBUTING.md) for source verification and release work.

## Documentation

Use the [documentation map](docs/README.md) for product journeys, architecture,
decisions, evidence, and release governance.

Licensed under the [MIT License](LICENSE).
