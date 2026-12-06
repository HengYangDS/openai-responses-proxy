# Design

## Context

`architecture_gaps` decides which directories below the product package are
packages, and reports each one the policy does not declare. Its predicate is the
directory's name: any child whose name does not begin with two underscores is a
package. That predicate answers a question about the name, not about the tree,
so a directory that holds nothing but ignored bytecode answers it wrongly in
both directions: it is reported as an undeclared package, and the declared
package it used to be is no longer reported missing. `tools/quality/repository/topology.py`
is the only owner of this decision; no policy field, test or document states it.

The repository declares six product domains (`cli`, `lifecycle`, `protocol`,
`relay`, `runtime`, `serving`), each with an `__init__.py`, and carries no
`.pyi` stub file (read 2026-12-07 in the lane).

## Goals / Non-Goals

**Goals:** the gate reports a package exactly when module source exists for it,
so a stale bytecode directory changes no verdict, and a declared package whose
sources are gone keeps failing.

**Non-Goals:** changing which domains are declared, when a package initializer
is required, or how imports are classified.

## Decisions

### D1. A package holds module source

A child directory counts as a package when at least one `*.py` file exists below
it.

Two alternatives were weighed and rejected.

Filtering the name `__pycache__` as well as the two-underscore prefix rejects
one spelling of the mistake rather than the mistake: a directory whose sources
were deleted, or any other tool's cache directory, still counts as a package.

Requiring `__init__.py` matches this repository's initializer contract exactly,
but it turns a true report into silence: a directory that holds modules and no
initializer is an undeclared package today, and that report is worth keeping.

The predicate is a property of the tree, so it stays correct when a tool invents
a new cache directory name. Cost if wrong: a package made of source no Python
loads — a data directory, or a stub-only package — would stop counting. This
repository has neither, and the gate's own report would name the directory
anyway the moment it held a module.

### D2. One reading, both directions

`actual_packages` feeds both the undeclared-package report and the
missing-package report, so the fix is one predicate on one expression rather
than a rule per direction.

## Risks / Trade-offs

- Both directions of the verdict rest on one expression, so a test that only
  asserts the undeclared case would leave the missing case free to regress. The
  test asserts both, in one fixture that holds bytecode only.
- The predicate walks each child directory, where the name test walked one
  entry. The gate runs on a bounded package tree and short-circuits at the first
  module, so the cost is a directory read per package child.
