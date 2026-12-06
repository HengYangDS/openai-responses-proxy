# Tasks

## 1. Prove the predicate

- [ ] 1.1 Add a test in `tests/quality/repository/test_topology.py` whose fixture
      holds a directory below the product package with nothing but a bytecode file,
      for one undeclared and one declared name, asserting that the first is not
      reported as an undeclared package and that the second still fails as missing.
      Done when the test fails on the current gate and its two assertions name those
      two reports.

## 2. Read the tree, not the name

- [ ] 2.1 Make `actual_packages` count a child directory only when module source
      exists below it. Done when the test of 1.1 passes and the whole topology
      module's tests pass.

## 3. Record the change for release

- [ ] 3.1 Add a `### Fixed` entry under `## [Unreleased]` in `CHANGELOG.md`
      naming the stale-bytecode verdict and the one directory the gate now reads.
      Done when the entry is present and the section keeps its Keep a Changelog
      shape.

## 4. Verify the repository's gates

- [ ] 4.1 Run governance, Vale, codespell, Nox quality and
      `openspec validate --all --strict` on the change's head. Done when each exits
      zero.
- [ ] 4.2 Read one independent review of the change. Done when every Important
      finding is answered in code or design.
