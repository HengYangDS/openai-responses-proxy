## 1. Matrix

- [ ] 1.1 Declare Python 3.14 alone in `#RuntimeMatrix.python`, read the floor and latest in `noxfile.py` by index, and
      run the behavior gate's `coverage` alone in `.ethos/profile.toml`, with the 3.14 session names and runtime
      Pythons (D1, D3). Done when the projections render without drift, `.config/ci/python-versions` reads `3.14`, and
      the tests that bind the matrix pass.
- [ ] 1.2 Declare one uv image per supported minor in `pipeline.cue` and derive the floor and latest images from it
      (D2). Done when both rendered variables name the 3.14 image and CUE refuses a matrix minor without one.

## 2. Static analysis and lock

- [ ] 2.1 Require `>=3.14,<3.15`, target `py314` in the Ruff carrier, resolve `uv.lock` again without `--upgrade`, and
      fix what Ruff and ty report at the new target (D4). Done when `uv lock --check` and the quality session pass.
- [ ] 2.2 Remove the `PTH110` exception and use `Path.exists` at its site (D5). Done when the quality session passes.

## 3. Documents

- [ ] 3.1 State the range by its owner in README, CONTRIBUTING, the release policy, the responsibilities policy, the
      OpenSpec project context and the Renovate description, and record the Change under `## [Unreleased]` in
      `CHANGELOG.md` (D6). Done when governance and the prose gate pass and no tracked document outside history lists
      3.12 or 3.13 as supported.

## 4. Verification

- [ ] 4.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves.
- [ ] 4.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer.
- [ ] 4.3 Pass the ETHOS full proof under a host ticket. Done when the proof of the lane head passes.
