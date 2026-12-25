# Tasks

## 1. Replace the per-rerun agreement

- [ ] 1.1 Rewrite the `## Runners` paragraph in `docs/guides/forge-operations.md` so an unacquired-only failure is rerun under the owner's standing agreement of 2026-12-24 without asking again for each rerun, reported to the owner, at least 30 minutes after the previous attempt, and ended by any job a runner took (D1, D2, D3). Done when the paragraph no longer says each later rerun needs the same agreement and keeps the verdict sentence.
- [ ] 1.2 Write the `release-governance` spec delta with the modified `A hosted job was never acquired` scenario, and record the change under `## [Unreleased]` in `CHANGELOG.md` (D1, D4). Done when `openspec validate --all --strict` and governance exit zero.
- [ ] 1.3 Run `mise run quick` and `mise run supply`. Done when each exits zero.

## 2. Verify

- [ ] 2.1 Read one independent review of the whole Change by a fresh session that has not seen it, and answer every finding in the documents.
- [ ] 2.2 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes.
