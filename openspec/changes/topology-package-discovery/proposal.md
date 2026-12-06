# Proposal

## Why

The architecture gate reports a product package that does not exist. It decides
which directories below the product package are packages by the directory's
name alone: anything whose name does not begin with two underscores counts. A
directory left behind with nothing but the bytecode a previous run wrote
therefore declares a package, so the gate reports
`architecture_undeclared_package` for a package no one wrote, and — the same
mistake read the other way — stays silent about a declared package whose
sources are gone while its bytecode remains. Both readings come from one
expression, and both make a contributor read the tree twice to learn which of
the two is true.

## What Changes

- The architecture gate counts a directory below the product package as a
  package only when module source exists below it, so a directory holding only
  bytecode declares nothing.
- A declared package with no module source below it — its initializer included —
  keeps failing as missing even when its bytecode is still present.
- The gate and the tests that name a package ask one function which directories
  are packages, so the two cannot read it differently.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-boundaries`: a new requirement states that a directory below the
  product package is a package only when module source exists below it, so
  bytecode alone declares nothing, and that a declared package with no module
  source still fails as missing. The baseline scenario for an undeclared package
  is unchanged.

## Impact

`tools/quality/repository/topology.py` and its tests. Nothing in the installed
payload changes: the architecture gate is a repository quality tool and is not
part of the product package or of any release asset. No change to client
addressing, the command line, the configured policy's field set, or the
supported platforms.
