# Tasks

## 1. Prove the predicate

- [x] 1.1 Add a test in `tests/quality/repository/test_topology.py` whose fixture
      holds a directory below the product package with nothing but a bytecode file,
      for one undeclared and one declared name, asserting that the first is not
      reported as an undeclared package and that the second still fails as missing.
      Done when the test fails on the current gate and its two assertions name those
      two reports. Evidence: `test_architecture_gate_reads_module_source_rather_than_a_directory_name`; red before 2.1, with the
      undeclared report present and the missing report absent.

## 2. Read the tree, not the name

- [x] 2.1 Make `actual_packages` count a child directory only when module source
      exists below it. Done when the test of 1.1 passes and the whole topology
      module's tests pass. Evidence: 24 passed at `ecaa2543`.
- [x] 2.2 Answer "which directories are packages" in one function, `package_children`,
      and make the gate and every test that names a package ask it. Done when no test
      restates the predicate. Evidence: `test_semantic_packages_are_declarative_and_facade_free`
      reads `package_children`; the review's Important finding was that it still read by
      directory name.

## 3. Record the change for release

- [x] 3.1 Add a `### Fixed` entry under `## [Unreleased]` in `CHANGELOG.md`
      naming the stale-bytecode verdict and the one directory the gate now reads.
      Done when the entry is present and the section keeps its Keep a Changelog
      shape. Evidence: `CHANGELOG.md` under `## [Unreleased]`.

## 4. Verify the repository's gates

- [x] 4.1 Run governance, Vale, codespell, Nox quality and
      `openspec validate --all --strict` on the change's head. Done when each exits
      zero. Evidence: governance, prose, spelling and quality `rc=0`, and
      `openspec validate --all --strict` 10/10, at `8bdaf8b6`; the commits after it change only this
      checklist, and the full proof covers the head that lands.
- [x] 4.2 Read one independent review of the change. Done when every Important
      finding is answered in code or design. Evidence: one Important (the second reader
      of the predicate, answered by 2.2), three Minor and six Nit answered in the code,
      the requirement, the design and the proposal.
