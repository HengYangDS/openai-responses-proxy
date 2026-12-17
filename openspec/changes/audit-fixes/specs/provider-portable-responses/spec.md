## MODIFIED Requirements

### Requirement: HTTP event-stream commitment and release are irreversible

Each HTTP Responses stream SHALL forward validated available events without
waiting to fill an application buffer or for upstream EOF. A blank line of a lone
CR SHALL also end an event. A terminal
`response.completed`, `response.incomplete`, or `response.failed` event SHALL
finish that response's stream; subsequent bytes SHALL NOT reopen or extend it.
This single-response HTTP contract SHALL NOT be applied to a persistent
WebSocket that can carry successive responses and steering events.

#### Scenario: A complete event arrives on a held-open chunked connection

- **WHEN** the upstream sends a terminal event but leaves its HTTP connection open
- **THEN** the client receives that complete response without waiting for EOF
- **AND** the upstream attempt is released without another request.

#### Scenario: An upstream separates events with a lone CR

- **WHEN** the upstream writes SSE events whose blank lines are `\r\r`
- **THEN** each event is parsed and forwarded as it arrives, like an LF or CRLF
  blank line
- **AND** the pending buffer does not grow to the stream buffer limit.

