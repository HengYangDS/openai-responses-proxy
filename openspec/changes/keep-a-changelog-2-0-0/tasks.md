## 1. Changelog check

- [ ] 1.1 Write failing tests. The check refuses a preamble that does not pin Keep a Changelog 2.0.0 and Semantic
      Versioning 2.0.0, an empty change type, and an `Unreleased` section or a release after 8.0.1 whose change types
      are out of urgency order. It accepts 8.0.1 and earlier in their published order.
- [ ] 1.2 Update the check in `tools/release/metadata.py` until the tests of 1.1 and the real `CHANGELOG.md` pass.

## 2. Documents

- [ ] 2.1 `CHANGELOG.md` pins both conventions, and its `Unreleased` section notes the switch.
- [ ] 2.2 The release policy names Keep a Changelog 2.0.0 and the interfaces a major version covers. The contribution
      guide carries the brief for writing changelog entries.

## 3. Verification

- [ ] 3.1 The pre-queue checks pass, one fresh independent review is answered, and the full ETHOS proof passes on the
      lane head.
