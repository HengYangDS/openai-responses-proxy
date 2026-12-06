## ADDED Requirements

### Requirement: A package is module source

A directory directly below the product package SHALL count as a package only
when module source exists below it. Ignored bytecode alone SHALL NOT declare a package, and
a declared package whose module source is absent SHALL fail as missing however
much bytecode remains where it was.

#### Scenario: A directory holds only bytecode

- **WHEN** a directory directly below the product package holds no module source
  and only bytecode that a previous run left behind
- **THEN** the architecture gate reports no undeclared package for it
- **AND** a declared package whose module source is absent still fails as
  missing.
