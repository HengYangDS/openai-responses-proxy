# Spec Delta

## MODIFIED Requirements

### Requirement: Paired empty tool results remain explicit

A correctly paired function or custom-tool result whose exact output is `""` or a
list of only empty text blocks SHALL retain its call kind and `call_id` with one
stable plaintext empty-result marker in the outbound request copy. The exception
SHALL NOT apply to ordinary dialogue, missing or null output, or an invalid pair.
A message of exactly one valid empty block, an assistant's `output_text` or a
developer's `input_text`, SHALL be omitted as non-semantic history.

#### Scenario: A paired tool result is textually empty

- **WHEN** a valid function or custom-tool output follows its matching call and its exact result is the empty string or a list of only empty text blocks
- **THEN** the outbound request retains the pair with the fixed empty-result marker
- **AND** it is not rejected as an empty dialogue message.

#### Scenario: A replay contains an empty assistant placeholder

- **WHEN** Codex replay contains an assistant message whose content is exactly one valid `output_text` block with an empty string
- **THEN** the proxy omits that non-semantic item before upstream I/O
- **AND** preserves every later provider-portable item in order.

#### Scenario: A single empty developer placeholder is omitted

- **WHEN** a developer message contains exactly one valid empty `input_text` block
- **THEN** the proxy omits that non-semantic item before upstream I/O
- **AND** preserves every later provider-portable item in order.

#### Scenario: A request holds only placeholders

- **WHEN** every input item of a request is an omitted placeholder
- **THEN** the proxy rejects the request locally instead of forwarding an empty input.

#### Scenario: Empty ordinary dialogue remains invalid

- **WHEN** a system, user, or synthesized dialogue message contains no portable text, including a list of only empty text blocks, or an assistant message has any other empty shape, or a developer message has any other empty shape
- **THEN** the proxy rejects the shape locally
- **AND** neither the empty-tool-result nor placeholder exception applies.
