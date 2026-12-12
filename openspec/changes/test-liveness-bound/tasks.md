# Tasks

## 1. State the rule

- [x] 1.1 Add the requirement. Done when
      `openspec/changes/test-liveness-bound/specs/quality-boundaries/spec.md`
      carries it as an ADDED requirement with four scenarios and
      `openspec validate --all --strict` reports 10 passed, 0 failed. Done: two requirements with five scenarios
      in all, 10 passed and 0 failed on `3a47fdfd` and again on `a7656b19`; the first single requirement was refused
      for running past 500 characters and was split.
- [x] 1.2 State it where a contributor reads it. Done when the "Change method"
      section of `CONTRIBUTING.md` has one bullet that names the requirement, the
      fixture constant and the two failures the bound covers. Done in `3a47fdfd`; the bullet names both
      requirements, `LIVENESS_SECONDS` and the specification path.
- [x] 1.3 Make the constant point at its source of truth. Done when the comment
      above `LIVENESS_SECONDS` in `tests/serving/handoff/fixtures.py` names the
      requirement instead of restating a rule that lives nowhere else, and the six
      non-native test files that import the constant still pass. Done in `a7656b19`, which also rewrapped the
      comment to ruff's 100-column limit after the first form was refused; the check's 3162 tests pass, and those
      six files are inside them.

## 2. Verify the change

- [x] 2.1 Run the repository gates on the final head. Done when `mise run quick`
      exits 0 and strict OpenSpec validation passes. `mise run check` exited 0 on `a7656b19` under one host ticket:
      3162 passed, 5 skipped, 112 deselected in 196.43 s, `dependencies:check` rc=0, queued 23:03:00Z, released
      23:07:14Z; strict OpenSpec validation 10 passed, 0 failed on the same head.
