## MODIFIED Requirements

### Requirement: Native release artifacts are reproducible

The same accepted source tree, locked supply chain, platform, architecture, and
release inputs SHALL produce byte-identical native assets. Standard-library
modules with nondeterministic bytecode serialization SHALL use supported
PyInstaller collection modes rather than a custom archive rewriter.

#### Scenario: Independent Linux Forges build one release

- **WHEN** the GitHub Linux job builds the same accepted tree with the locked
  Linux toolchain at two distinct checkout roots
- **THEN** its native archives and executables have identical SHA-256 digests.
