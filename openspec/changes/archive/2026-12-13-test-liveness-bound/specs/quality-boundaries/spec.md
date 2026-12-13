## ADDED Requirements

### Requirement: A test asserts a product budget where the product exposes it

Where the product exposes the budget it arms — through the status, the error code,
the timeout the connection or stream carries, or a clock the test steps — a test
guarding that budget SHALL assert it through that observation and SHALL NOT rest
on an elapsed-time comparison alone. Where the product exposes no such
observation, the elapsed bound MAY be the separation, and the test's comment SHALL
say that it is.

#### Scenario: A test guards an exchange budget

- **WHEN** a test bounds an exchange, a read or a write whose budget the product
  arms
- **THEN** it asserts that budget through one of those observations where the
  product exposes one
- **AND** where it exposes none, the test's comment states that its elapsed bound
  is the separation, and why no observation exists.

#### Scenario: The product refunds or extends a budget

- **WHEN** the product computes a remaining budget rather than arming the
  configured one
- **THEN** the test records the value the product armed at that point
- **AND** a fresh arming of the full budget fails the assertion.

### Requirement: A test's elapsed bound states liveness

A test that measures elapsed time to show that a bounded operation returned SHALL
compare it with one bound declared for the suite it belongs to, and SHALL read
that time from a clock the test does not patch. A test whose own budget leaves
less headroom than that bound declares its own bound, and states the headroom it
covers.

#### Scenario: The elapsed bound is read

- **WHEN** a test reads the elapsed time it compares with its bound
- **THEN** the reading comes from a clock the test does not patch
- **AND** patching the product's clock cannot make that assertion pass whatever
  the code does.

#### Scenario: A test's budget leaves less headroom than the declared bound

- **WHEN** a test's own budget is close enough to the declared bound that the
  bound would be stricter than the product's behavior
- **THEN** the test declares its own bound
- **AND** its comment states the headroom that bound covers.

#### Scenario: A reviewer reads a new timing assertion

- **WHEN** a change adds or edits a timing assertion
- **THEN** `CONTRIBUTING.md` names these requirements and the constant the
  repository declares
- **AND** the constant's comment says what it covers without restating them.
