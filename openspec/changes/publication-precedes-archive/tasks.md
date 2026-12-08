# Tasks

## 1. State the order

- [ ] 1.1 Write the release Change's order into
      `docs/governance/release-and-change-policy.md`, beside the
      delivery-inclusive rule it extends: land the release record, create and
      publish the tag, publish both Releases and read them back, tick the
      publication tasks from that evidence, then archive and prove the archive
      head. Done when the policy names all five steps and the tick rule, and
      no other section contradicts them.

## 2. Verify the record

- [ ] 2.1 Run governance and `openspec validate --all --strict`. Done when
      each exits zero and the rendered Markdown keeps the paragraph and list
      structure the formatter accepts. The prose gates (Vale among them) run
      in the full proof, not in the repository's own sessions.
- [ ] 2.2 Read one independent review of the Change. Done when every Important
      finding is answered.
