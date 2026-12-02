## 1. Changelog check

- [x] 1.1 Write failing tests: the check refuses a preamble that does not pin Keep a Changelog 2.0.0, and one that does
      not pin Semantic Versioning 2.0.0, naming the missing convention.
- [x] 1.2 Update the check in `tools/release/metadata.py` until the tests of 1.1 and the real `CHANGELOG.md` pass.

## 2. Documents

- [x] 2.1 `CHANGELOG.md` pins both conventions, and an entry under `Unreleased` notes the switch.
- [x] 2.2 The release policy names Keep a Changelog 2.0.0 and the interfaces a major version covers. The contribution
      guide carries the brief for writing changelog entries.

## 3. Verification

- [ ] 3.1 The pre-queue checks pass, one fresh independent review is answered, and the full ETHOS proof passes on the
      lane head.
