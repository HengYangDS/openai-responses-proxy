# Tasks

## 1. State the order

- [x] 1.1 Write the release Change's order into
      `docs/governance/release-and-change-policy.md`, beside the
      delivery-inclusive rule it extends: commit the release record, create and
      publish the signed tag, create the Releases that the declared topology
      selects from the one verified bundle and read them back, tick the
      publication tasks from that evidence, then archive and prove the archived
      head. Done when the policy names all five steps and the tick rule, and no
      other section contradicts them. Written at `9564ffa5`, then corrected
      after review so that a one-sided topology stays publishable and the first
      step names a commit rather than a land.

## 2. Verify the record

- [x] 2.1 Run governance and `openspec validate --all --strict`. Done when
      each exits zero and the rendered Markdown keeps the paragraph and list
      structure the formatter accepts. On `9564ffa5` governance exited zero
      and `openspec validate` passed 10 of 10.
- [x] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered. A fresh review session returned block with two
      Important findings. First, the proposal's account of 8.0.4 was untrue:
      its publish tasks were ticked in `374f6fb9` after its tag and Releases,
      and were still open at the tagged head `bfae6e92`. Second, the new rule
      made both Forges' Releases an unconditional precondition of archive,
      although the same section's one-sided publication and the specification's
      reduced authority topology allow one. Both are answered: the proposal and
      design now describe 8.0.4 accurately and give 8.0.5's real cost, and the
      rule names the declared topology. Its Minor, that the first step should
      say commit rather than land, is answered the same way.
