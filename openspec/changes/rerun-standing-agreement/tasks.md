# Tasks

## 1. Replace the per-rerun agreement

- [x] 1.1 Rewrite the `## Runners` paragraph in `docs/guides/forge-operations.md` so an unacquired-only failure is rerun under the owner's standing agreement of 2026-12-24, given for a landing and its publications until they are done, without asking again for each rerun: report the run and each rerun to the owner, at least 30 minutes between reruns, and any job a runner took ends the reruns as a verdict (D1, D2, D3). Done when the paragraph no longer says each later rerun needs the same agreement and keeps the verdict sentence. `3470bef`: the review's Important finding answered; the paragraph names the agreement's scope and end, reports the run and each rerun, and keeps the verdict sentence.
- [x] 1.2 Write the `release-governance` spec delta with the modified `A hosted job was never acquired` scenario, and record the change under `## [Unreleased]` in `CHANGELOG.md` (D1, D4). Done when `openspec validate --all --strict` and governance exit zero. OpenSpec 10 passed; the delta states the scope and the report; governance rc=0.
- [x] 1.3 Run `mise run quick` and `mise run supply`. Done when each exits zero. quick 660 passed, 26 deselected, 7 subtests passed; `mise run supply` after 1.4: 0 moves due, 8 held, 46 rows.
- [x] 1.4 Refresh the supply at this close and rewrite the reading (D5). Done when `uv lock --upgrade` and `npm update --package-lock-only` moved what the age admits, `mise run supply:write` wrote a reading after the Change's creation, and `mise run supply` reports no move due. `python-discovery` 1.9.15 -> 1.9.16 and `tar` 8.1.12 -> 8.2.0 moved; the reading of 2026-12-25T04:43:05Z holds 46 rows, 0 moves due, 8 held; `mise run supply` exits zero with 0 moves due.

## 2. Verify

- [x] 2.1 Read one independent review of the whole Change by a fresh session that has not seen it, and answer every finding in the documents. A fresh reviewer read `66893702..6702c59a` and found one Important (the guide and spec stated the agreement without scope or end; the design's 12-25 owner words read as acceptance) and six Minor (spec verb and missing rerun report, guide ordering of the agreement, redundant stop clause, D3 claim, CHANGELOG omitting the run report); answered in `3470bef`.
- [x] 2.2 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes. The proof of `4f07653` passed under one host ticket: 10 gates, verdict pass proven, attestation `ec3369ef84606bcb6ac9729c3172c5db0a003f541f7d47c07c478275e6c7c9b6`; admitted 05:17:33Z, released 05:21:44Z.
