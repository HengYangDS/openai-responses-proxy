# Tasks

## 1. Pin the policy option shapes

- [x] 1.1 Add a test in `tests/forge/test_dependency_proposals.py` that every boolean option the policy declares, the `enabled` flag of its `dependencyDashboard` object, the security rule's automerge flag and each package rule's `enabled` and `automerge` flags are booleans (D2). Done when it fails against a policy with a wrongly typed option and passes against the current policy.
- [x] 1.2 Keep `dependencyDashboard` in its object form (D1) and add the fast-forward note to the policy description (D3). Done when `mise run dependencies:check` validates the policy at rc=0 and the policy tests pass.
