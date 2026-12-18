## MODIFIED Requirements

### Requirement: Every Responses request is projected to a provider-portable form

Before upstream I/O, the proxy SHALL project the current request through one
proved portability grammar, preserving portable input and generation settings.
It SHALL remove provider-bound continuation and optional encrypted replay state,
set `store=false`, and omit requests for `reasoning.encrypted_content`. Required
encrypted agent tasks SHALL keep their native envelope and exact ciphertext on
the first attempt; upstream rejection SHALL NOT substitute a header-only task.

#### Scenario: A stored conversation changes provider

- **WHEN** a request contains `previous_response_id`, `conversation`,
  `prompt_cache_key`, stored-item references, replayed reasoning items such as
  `rs_*`, optional encrypted output, or another provider-owned continuation
  structure
- **THEN** none of that provider-bound state is sent to the selected upstream
- **AND** the upstream receives `store=false` with the remaining portable
  dialogue, complete tool history, and supported controls
- **AND** no client setting, JSONL, SQLite, history item, or model metadata is
  read or modified.

#### Scenario: A new request has no replay state

- **WHEN** a valid Responses request contains only provider-neutral input and
  generation settings
- **THEN** the projection preserves those semantics, sets `store=false`, and
  does not manufacture a continuation identifier, stored item, or decrypted
  value.

#### Scenario: Codex declares tools for the current turn

- **WHEN** a request contains a valid `additional_tools` control with a tool
  catalog, including an explicitly empty catalog during native compaction
- **THEN** the projection preserves that current-turn control, including its
  declared role, catalog, and client item identity, rather than deleting it as
  auxiliary replay history
- **AND** malformed outer controls are rejected before upstream I/O
- **AND** shrinking recovery retains the tool catalog and compaction intent or
  declines recovery instead of silently changing the available tools.

#### Scenario: Portable content is projected

- **WHEN** canonical dialogue, complete tool relationships, payload-free
  compaction controls, or supported non-text agent content is present
- **THEN** the projection keeps it representable
- **AND** every bounded recovery preserves the same projection
- **AND** no client configuration or conversation store is consulted or changed.

#### Scenario: Codex requests remote compaction

- **WHEN** Codex appends the payload-free `{"type":"compaction_trigger"}`
  request control to portable dialogue
- **THEN** the projection preserves that exact control item for the upstream
  Responses compaction request
- **AND** any additional field on that control is rejected locally as an
  unproved request shape.

#### Scenario: A conversation changes providers repeatedly

- **WHEN** a subsequent request switches among provider routes
- **THEN** the outbound request uses `store=false`
- **AND** no optional reasoning or continuation binding crosses the provider boundary
- **AND** portable user and plaintext agent content remains replayable; an
  encrypted delegation that the selected upstream explicitly refuses with
  `invalid_encrypted_content` before downstream commitment is retried once with
  its body replaced by the explicit omission marker and the refusal recorded.

### Requirement: Portable dialogue and tool relationships are preserved

The proxy SHALL preserve role-valid dialogue, agent author/recipient/phase,
complete function/custom-tool call-output pairs, and standalone deliveries with
explicit portable provenance. Assistant, plaintext synthesized-agent, and
standalone history SHALL use Easy Input Message strings; instructions, user
content, and paired output lists SHALL use input-content grammar. Paired outputs
SHALL NOT depend on provider IDs or opaque metadata.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** an admitted function or custom-tool output carries provider bookkeeping
- **THEN** its outbound pair keeps the call identity, kind, and visible output
  using input-content grammar
- **AND** the outbound form needs no provider item ID, status, annotation,
  namespace, or opaque metadata.

#### Scenario: Text and paired calls are replayed

- **WHEN** a request contains text messages, a plaintext agent message, a function call
  and output, and a custom-tool call and output
- **THEN** the upstream receives equivalent role-valid portable text and both
  complete call-output pairs
- **AND** every paired output retains the matching `call_id` and call kind.

#### Scenario: Namespaced function output is replayed

- **WHEN** a valid function output follows its matching call and carries the
  optional namespace metadata emitted by Codex
- **THEN** the upstream receives the complete provider-portable call-output pair
- **AND** the namespace metadata is not required or forwarded
- **AND** any other unproved output field is still rejected before upstream I/O.

#### Scenario: Standalone cross-task delivery is replayed

- **WHEN** Codex replays a standalone function output with a non-empty item ID,
  tool name, namespace, and visible output but no `call_id`
- **THEN** the upstream receives one provider-neutral assistant message that
  preserves the tool name, namespace, and visible output
- **AND** the proxy does not invent a function call, call identity, or
  provider-bound continuation.
- **AND** shared diagnosis and recovery classify it as independent delivery,
  not an orphaned pair; repeated item IDs across standalone and paired outputs
  remain local rejections, and custom-tool outputs do not inherit this shape.

#### Scenario: Assistant content is normalized for replay

- **WHEN** an assistant message or projected plaintext agent message contains
  `input_text`, `output_text`, or refusal content from stored history
- **THEN** its portable assistant representation uses a deterministic string
  that preserves the visible text and phase
- **AND** it does not require output-item ID, status, annotation, or typed
  output content from the prior provider.

#### Scenario: Instruction and user content remain input

- **WHEN** a system, developer, or user message contains typed text from stored
  history
- **THEN** its portable representation uses `input_text`
- **AND** no assistant-only output block is emitted for that role.

#### Scenario: An agent message carries an encrypted task

- **WHEN** a valid agent message contains nonempty encrypted task content,
  with or without a visible routing header
- **THEN** the original message kind, author, recipient, content order and
  ciphertext remain unchanged on the first attempt; local bookkeeping metadata
  is removed
- **AND** a missing, empty, malformed or unknown ciphertext field is rejected
  rather than replaced by a header-only task or a fabricated plaintext result
- **AND** on the degraded attempt the ciphertext is omitted, the explicit
  omission marker is present even when routing header or visible text remains,
  and the routing header never stands alone as the task
- **AND** shrinking recovery cannot discard this native control input.

#### Scenario: An agent or tool output has only opaque ciphertext

- **WHEN** an agent or ordinary paired tool output has no plaintext beyond
  its opaque ciphertext
- **THEN** the agent keeps its native encrypted envelope, while an ordinary
  historical tool output keeps its explicit omission marker in input grammar
- **AND** the proxy does not claim to decrypt or reconstruct that history. This
  behavior does not apply to required agent-task messages.

#### Scenario: A selected Provider cannot decrypt native delegation

- **WHEN** an encrypted agent task receives HTTP 400 with
  `type=invalid_request_error` and `code=invalid_encrypted_content`, or a
  stream error carrying that code, before any downstream bytes are committed
- **THEN** the proxy makes one more upstream attempt in which each encrypted
  agent task body is replaced by the explicit omission marker while its routing
  header remains
- **AND** the marker, never the header alone, stands for the unreadable task;
  the proxy does not decrypt or fabricate the task
- **AND** the original encrypted task and local conversation history remain
  unchanged.

#### Scenario: Classified DMX retry preserves the projected bytes

- **WHEN** the normal provider-portable request receives the exact classified
  DMX empty-response error
- **THEN** the proxy retries the current projected attempt bytes exactly once
- **AND** it does not rebuild replay, restore an older request body, or recreate
  a provider-bound assistant typed-block shape.

#### Scenario: Replay contains an inline screenshot

- **WHEN** image-capable input contains an HTTP(S) image URL or a nonempty,
  strictly Base64-encoded PNG, JPEG, WebP, or GIF data URL
- **THEN** the shared content projection retains its original URL, detail, and
  order in dialogue and paired tool-output input, including image-only content
- **AND** repeated projection and classified retries preserve the image bytes
  without increasing the omitted-image count
- **AND** validation performs no filesystem access, network fetch, raster
  decoding, or image re-encoding; local file references and malformed image
  transports retain their existing disposition.

#### Scenario: Classified DMX retry retains replayable input images

- **WHEN** the normal portable request contains a validated remote or inline
  `input_image` in system, developer, user, or tool-output input content and
  receives the exact classified DMX empty-response error
- **THEN** the byte-identical retry preserves that image on input grammar
- **AND** it does not turn valid non-text input into a local exhausted 503.

#### Scenario: Recovery contains non-text agent content

- **WHEN** a recoverable response contains valid non-text agent items
- **THEN** recovery preserves their provider-portable semantic representation
- **AND** does not fabricate text or require provider-bound identifiers.

## ADDED Requirements

### Requirement: A pre-commit encrypted delegation refusal degrades once

When the selected upstream explicitly refuses an encrypted agent task with
`invalid_encrypted_content` before any downstream bytes are committed, the
proxy SHALL make exactly one more upstream attempt with each encrypted agent
task body replaced by the explicit omission marker and its routing header kept.
The proxy SHALL NOT decrypt or fabricate the task, and SHALL relay a second
refusal, a refusal after commitment, or a request with no encrypted agent task
without another degraded attempt.

#### Scenario: A stream refusal arrives before commitment

- **WHEN** a stream carries a top-level `error` event or a `response.failed`
  event with `code=invalid_encrypted_content` before any downstream byte is
  written
- **THEN** the proxy writes nothing from that stream and sends one degraded
  request
- **AND** the degraded response is relayed.

#### Scenario: A refusal arrives after downstream commitment

- **WHEN** any downstream byte has already been written
- **THEN** the refusal is relayed without another upstream request.

#### Scenario: The degraded attempt is refused too

- **WHEN** the degraded attempt also receives `invalid_encrypted_content`
- **THEN** the proxy relays that refusal without another upstream request.

#### Scenario: The request has no encrypted agent task

- **WHEN** a request receives `invalid_encrypted_content` but carries no
  encrypted agent task to degrade
- **THEN** the refusal is relayed without another upstream request.

#### Scenario: The refusal and recovery are counted

- **WHEN** an upstream refuses with `invalid_encrypted_content` on the HTTP or
  the stream path
- **THEN** the proxy records the `provider_bound_encrypted_content`
  classification, counts the degraded attempt when one is made, and logs
  neither ciphertext nor message text.
