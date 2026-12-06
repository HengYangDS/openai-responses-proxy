# Design

## Context

`architecture_gaps` decides which directories below the product package are
packages, and reports each one the policy does not declare. Its predicate was the
directory's name: any child whose name does not begin with two underscores was a
package. That predicate answers a question about the name, not about the tree,
so a directory that holds nothing but ignored bytecode answers it wrongly in
both directions: it is reported as an undeclared package, and the declared
package it used to be is no longer reported missing. The decision had no single
owner either: the gate expressed it inline, and one test restated it, so a
repair to the gate alone would have left the second reading in place.

The repository declares six product domains (`cli`, `lifecycle`, `protocol`,
`relay`, `runtime`, `serving`), each with an `__init__.py`, and carries no
`.pyi` stub file (read 2026-12-07 in the lane).

## Goals / Non-Goals

**Goals:** the gate counts a directory as a package exactly when module source
exists below it, so a stale bytecode directory changes no verdict, and a declared
package whose module source is gone keeps failing. One function answers which
directories are packages, and the gate and the tests both ask it.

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
a new cache directory name, and a directory counts whatever its name when module
source exists below it. Cost if wrong: a package made only of source that no
Python module loader reads — a stub-only package of `.pyi` files — would stop
counting. This repository carries no stub file, and a package that holds a
module is counted the moment it holds one.

### D2. One reading, both directions

Which directories are packages is answered by one function, `package_children`,
because the gate and every test that names a package need the same answer and
two copies of the decision drift apart — the first repair of this defect left a
test reading by name while the gate read by source. That one answer feeds both
the undeclared-package report and the missing-package report, so the fix is a
predicate rather than a rule per direction.

## Risks / Trade-offs

- Both directions of the verdict rest on one expression, so a test that only
  asserts the undeclared case would leave the missing case free to regress. The
  test asserts both, in one fixture that holds bytecode only.
- The predicate walks each child directory, where the name test walked one
  entry. The gate runs on a bounded package tree and short-circuits at the first
  module, so the cost is a directory read per package child.
