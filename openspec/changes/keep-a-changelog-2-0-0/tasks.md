## 1. Changelog check

- [x] 1.1 Write failing tests: the check refuses a preamble that names a Keep a Changelog or Semantic Versioning
      version, and one that omits the convention sentence, naming what it needs.
- [x] 1.2 Update the check in `tools/release/metadata.py` until the tests of 1.1 and the real `CHANGELOG.md` pass.

## 2. Documents

- [x] 2.1 `CHANGELOG.md`'s preamble carries the versionless convention sentence.
- [x] 2.2 The release policy names Keep a Changelog, versioned by Semantic Versioning, with the version left to
      ETHOS's pin, and the interfaces a major version covers. The contribution guide carries the brief for writing
      changelog entries.

## 3. Verification

- [ ] 3.1 The pre-queue checks pass, one fresh independent review is answered, and the full ETHOS proof passes on the
      lane head.
