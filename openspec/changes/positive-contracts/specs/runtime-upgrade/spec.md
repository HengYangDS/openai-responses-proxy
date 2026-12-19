## REMOVED Requirements

### Requirement: Native release artifacts are reproducible

**Reason**: Its scenario named two Forges and attributed path independence to a
second builder; the repository declares GitHub alone. The obligation is restated
as "Native release artifacts are reproducible across checkout roots".

**Migration**: None.

## ADDED Requirements

### Requirement: Native release artifacts are reproducible across checkout roots

The same accepted source tree, locked supply chain, platform, architecture, and
release inputs SHALL produce byte-identical native assets. Standard-library
modules with nondeterministic bytecode serialization SHALL use supported
PyInstaller collection modes rather than a custom archive rewriter.

#### Scenario: Two checkout roots build one release

- **WHEN** the repository release build runs twice at two distinct checkout
  roots with the same accepted tree and locked Linux toolchain
- **THEN** its native archives and executables have identical SHA-256 digests.
