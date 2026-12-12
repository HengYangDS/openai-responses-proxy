## ADDED Requirements

### Requirement: A test asserts a product budget where the product arms it

Where a test guards a budget the product arms — an exchange, a read, a write, a
handoff receive — SHALL assert that budget through the status, the error code,
the timeout the connection or stream carries, or a clock the test steps itself.
It SHALL NOT rest on an elapsed-time comparison to show the budget was honored.

#### Scenario: A test guards an exchange budget

- **WHEN** a test bounds an exchange, a read or a write whose budget the product
  arms
- **THEN** the test asserts that budget through one of those four observations
- **AND** the path the test refuses fails that assertion, not only a timing one.

#### Scenario: The product refunds or extends a budget

- **WHEN** the product computes a remaining budget rather than arming the
  configured one
- **THEN** the test records the value the product armed at that point
- **AND** a fresh arming of the full budget fails the assertion.

### Requirement: A test's elapsed bound states liveness

A test that measures elapsed time to show that a bounded operation returned SHALL
compare it with a bound declared once for the tests sharing its budget class, read
from a clock the test does not patch. A test whose own budget is not far below
that bound SHALL declare its own, stating the hosted-runner delay it covers.

#### Scenario: The elapsed bound is read

- **WHEN** a test reads the elapsed time it compares with its bound
- **THEN** the reading comes from a clock the test does not patch
- **AND** patching the product's clock cannot make that assertion pass whatever
  the code does.

#### Scenario: A test's budget approaches its class's bound

- **WHEN** a test's own budget is not far below the bound its class declares
- **THEN** the test declares its own bound
- **AND** that declaration states the largest hosted-runner delay recorded for
  that budget class.

#### Scenario: A reviewer reads a new timing assertion

- **WHEN** a change adds or edits a timing assertion
- **THEN** `CONTRIBUTING.md` names these requirements and the constant the
  repository declares
- **AND** the constant's comment says what it covers without restating them.
