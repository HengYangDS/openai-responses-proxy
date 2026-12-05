## 1. Matrix

- [x] 1.1 Declare Python 3.14 alone in `#RuntimeMatrix.python`, read the floor and latest in `noxfile.py` by index, and
      run the behavior gate's `coverage` alone in `.ethos/profile.toml`, with the 3.14 session names and runtime
      Pythons (D1, D3). Done when the projections render without drift, `.config/ci/python-versions` reads `3.14`, and
      the tests that bind the matrix pass. On `29f4db20` governance reports no drift, the file reads `3.14`, and the
      `ci`, `forge` and `quality` test packages pass; their matrix tests read `.config/ci/python-versions`.
- [x] 1.2 Declare one uv image per supported minor in `pipeline.cue` and derive the floor and latest images from it
      (D2). Done when both rendered variables name the 3.14 image and CUE refuses a floor or latest minor without an
      image. Both variables in `.gitlab-ci.yml` name it; with `3.15` added to the matrix in a copy, `cue export`
      stopped at `undefined field: "3.15"`.

## 2. Static analysis and lock

- [x] 2.1 Require `>=3.14,<3.15`, target `py314` in the Ruff carrier, resolve `uv.lock` again without `--upgrade`, and
      fix what Ruff and ty report at the new target (D4). Done when `uv lock --check` and the quality session pass.
      Both pass on `29f4db20`; Ruff reported `TC003` at seven sites and reformatted 26 files at the new target, and ty
      reported nothing.
- [x] 2.2 Remove the `PTH110` exception and use `Path.exists` at its site (D5). Done when the quality session passes.
      It passes on `29f4db20`.

## 3. Documents

- [x] 3.1 State the range by its owner in README, CONTRIBUTING, the release policy, the responsibilities policy, the
      OpenSpec project context and the Renovate description, and record the Change under `## [Unreleased]` in
      `CHANGELOG.md` (D6). Done when governance and the prose gate pass and no tracked document outside history lists
      3.12 or 3.13 as supported. Both pass on `29f4db20`; the minors remain only in the changelog's history, the
      context of `ethos-beta-13-supply` and the archived Changes, two dated evidence records and the main
      specifications, which this Change's deltas replace.

## 4. Verification

- [x] 4.1 Pass the pre-queue checks and every test package that the interpreter matrix runs. Done when each passes on
      the head that the proof proves. On `8b485b2b` governance, prose, spelling and the quality session pass, and the
      `ci`, `forge`, `quality` and `serving.handoff` packages pass (838 tests, `native_observer` and
      `native_distribution` deselected because this lane builds no released executable).
- [x] 4.2 Answer one fresh independent review of the whole Change in code or design. Done when every finding has an
      answer. Reviewed on 2026-12-05 at `ea908046`: no Critical, two Important (the release policy still named the
      `tests` session as a proof gate; the handoff control's nesting case left the decoder's `RecursionError` branch
      untested) and six Minor, all answered in `8b485b2b`: the policy names `quality` and `coverage`, a decoder that
      raises proves the refusal (it fails with the branch removed), D2 and task 1.2 say the floor and latest images are
      what CUE refuses to leave out, the metadata test derives the requirement from the matrix, a new test holds the
      proof profile to the matrix floor, and the changelog and the observation mocks name the platforms and version
      they have.

The former task 4.3, the ETHOS full proof under a host ticket, carries no checkbox: the proof is a lifecycle
precondition, not a task. The proof of `40eb506f` passed under one ticket (verdict pass, state proven, no gaps, 10
gates, attestation `5381244b`), and that head is the one the landing accepts. A first run on `835a7c4e` failed on one
release-metadata test case and is answered in `40eb506f`.
