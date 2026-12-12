# Tasks

## 1. State the rule

- [ ] 1.1 Add the requirement. Done when
      `openspec/changes/test-liveness-bound/specs/quality-boundaries/spec.md`
      carries it as an ADDED requirement with four scenarios and
      `openspec validate --all --strict` reports 10 passed, 0 failed.
- [ ] 1.2 State it where a contributor reads it. Done when the "Change method"
      section of `CONTRIBUTING.md` has one bullet that names the requirement, the
      fixture constant and the two failures the bound covers.
- [ ] 1.3 Make the constant point at its source of truth. Done when the comment
      above `LIVENESS_SECONDS` in `tests/serving/handoff/fixtures.py` names the
      requirement instead of restating a rule that lives nowhere else, and the six
      non-native test files that import the constant still pass.

## 2. Verify the change

- [ ] 2.1 Run the repository gates on the final head. Done when `mise run quick`
      exits 0 and strict OpenSpec validation passes.
