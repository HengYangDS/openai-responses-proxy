# Design

## Context

The two holds were declared on 2026-12-10 as a waiting state, each naming the release that lifts it. This design
re-reads both conditions against the registry and the repository before moving anything, because a hold reason is
prose and nothing checks it.

Measured in this lane on 2026-12-10 between 18:50Z and 19:00Z (2026-12-11 02:50–03:00 CST):

| Fact                                | Value                                                                           | How it was read                                                                                            |
| ----------------------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Now                                 | 2026-12-10T18:53Z                                                               | `date -u`, and the HTTP `Date` of `api.github.com` (18:53:34Z) and `ghcr.io` (18:53:52Z)                   |
| uv 0.13.14 first upload             | 2026-12-10T14:47:38Z                                                            | PyPI's release file times, which is the source `supply_sources._pypi` reads for this pin                   |
| Declared age                        | `1 day, 0:30:00`                                                                | `age` in `docs/evidence/supply-reading.json`                                                               |
| Age line for uv                     | 2026-12-11T15:17:38Z = 23:17:38 CST                                             | that upload plus the declared age, `1 day, 0:30:00`                                                        |
| `python:3.14.11-bookworm`           | index `sha256:79db614891363dab29381bf6fd091cad93450a35e6dc2305465e327d7796bb0d` | registry `HEAD`; the same method reproduces today's pinned `sha256:13a57226…4ac9ca` for `3.14.10-bookworm` |
| uv `0.13.14-python3.14-trixie-slim` | index `sha256:edc1cbef5044ece3f59957f8d62341d41057aee9841199f13fc812fcdd1d5bd9` | same method; reproduces the pinned `sha256:5a81133c…83024e` for `0.13.13`                                  |
| Renovate `45.25.2`                  | index `sha256:e2aadc3ae020a057e6c8bffc3a3d464c83275fe0e6382e6ac540e6af91e42fdd` | same method; reproduces the pinned `sha256:a9252538…f75382f` for `45.24.7`                                 |
| Both images' interpreter            | `PYTHON_VERSION=3.14.11`, `PYTHON_SHA256=700b6544…e6335`                        | image config blob of each arm64 manifest                                                                   |
| Standalone aarch64 3.14.11          | `cpython-3.14.11+20261210-aarch64-unknown-linux-gnu-install_only.tar.gz`        | python-build-standalone release 20261210, asset list                                                       |
| Supply reading, live                | 2 moves due, 9 held, 48 rows                                                    | `mise run supply` at 2026-12-10T18:57:52Z; its first `uv` `newest` cell is withdrawn below                 |

The age line is read from the source this repository's own reading uses, not from a more convenient one: `uv`
resolves through PyPI (`tools/quality/supply_sources.py:334-335`), whose first file for 0.13.14 is stamped
2026-12-10T14:47:38Z. GitHub's release record for the same tag says 15:16:26Z, which is not the anchor a
`mise run supply` applies, and the declared age carries Renovate's 30-minute buffer on top of 24 hours.

Corrected at review, 2026-12-11 06:2x CST: the live row first read "2 moves due, 9 held, 48 rows; `uv` newest
`0.13.13`". That `newest` value cannot be from the 18:57:52Z run — the same table dates 0.13.14's first upload to
14:47:38Z, four hours earlier — and `supply.py report` prints no `newest` value at all. It was copied from the
committed reading of 13:35:33Z, which this table cites only for the age line. The clause is withdrawn; the row's
counts stand as read.

The digest method is stated with its own check because a digest read for a multi-platform tag depends on the
`Accept` header: a request that accepts only a single-platform manifest answers with that manifest's digest. Both
current pins are reproduced exactly by the method used for the new tags, so the four new digests are comparable
with the ones they replace.

## Goals / Non-Goals

**Goals:**

- The release runtime runs the interpreter the supply admits, and nothing in the hold table names a condition that
  has expired.

**Non-Goals:**

- No release, installation or service lifecycle; no change to the supported Python line, the `requires-python` range
  or any job's shape.

## Surfaces

| What                      | File                                                            | Today                                      | After                                      |
| ------------------------- | --------------------------------------------------------------- | ------------------------------------------ | ------------------------------------------ |
| Development Python        | `.config/mise/config.toml` `[tools] python`                     | `"3.14.10"`                                | `"3.14.11"`                                |
| Release Python projection | `.config/mise/python-release` (from `#ReleaseRuntime.python`)   | `3.14.10`                                  | `3.14.11`                                  |
| Release image             | `.config/ci/graph/toolchains.cue` `#ReleaseRuntime.linuxImage`  | `python:3.14.10-bookworm@sha256:13a57226…` | `python:3.14.11-bookworm@sha256:79db6148…` |
| Release image projection  | `.config/ci/linux-release-image`                                | same as above                              | same as above                              |
| uv                        | `.config/mise/config.toml` `[tools] uv`                         | `"0.13.13"`                                | `"0.13.14"`                                |
| uv's own floor            | `.config/mise/uv.toml` `required-version`                       | `"==0.13.13"`                              | `"==0.13.14"`                              |
| GitLab uv image           | `.config/ci/peers/gitlab/pipeline.cue` `_uvPythonImages."3.14"` | `uv:0.13.13-…@sha256:5a81133c…`            | `uv:0.13.14-…@sha256:edc1cbef…`            |
| Holds                     | `.config/checks/supply/policy.toml` `[hold]`                    | `python`, `python-release-image`           | empty table                                |
| Renovate image            | `.config/mise/config.toml` `[vars] renovate_image`              | `45.24.7@sha256:a9252538…`                 | `45.25.2@sha256:e2aadc3a…`                 |

`.gitlab-ci.yml`, `.github/workflows/verify.yml`, `.github/workflows/admission.yml`, `.config/mise/python-release`
and `.config/ci/linux-release-image` are projections of the CUE graph (`PROJECTIONS` in `tools/ci/project.py`);
`.config/mise/mise.lock` is written by `mise lock`. None of them is edited by hand.

## Decisions

**D1 — One Change for every surface, because a partial move is refused.** `noxfile._assert_release_runtime`
requires the running interpreter to equal both `.config/mise/python-release` and the version in the release image
tag, so `[tools] python`, `#ReleaseRuntime.python` and `#ReleaseRuntime.linuxImage` move together.
`tests/quality/test_verification.py` requires the GitLab uv image's tag to equal `.config/mise/uv.toml`
`required-version` and the projection to carry it twice, so `[tools] uv`, `required-version` and
`_uvPythonImages` move together. The two couplings are what makes this one change rather than four.

**D2 — `skip_specs: true`.** `release-governance` already states the rule and the hold. "Every Change SHALL read
its declared supply inputs before it is archived and move each pin to its newest stable release that has passed
the release age" is the action; the scenario "A pin's admitted release cannot run" is the hold, and
`.config/checks/supply/policy.toml` already carries its own removal instruction: "Remove this entry when a pinned
image ships the admitted release". No requirement text changes, so no delta spec is written.

**D3 — Both holds go together, and `[hold]` stays as an empty table.** `python-release-image` holds only because
`python` does ("the release session refuses an interpreter other than this image's"); with `python` moved, keeping
it would hold a pin whose reason no longer exists. The table stays because the hold is the specification's own
mechanism and this file is its declared site; `supply.holds()` reads an empty table as no hold.

**D4 — The reading is rewritten once, after every move.** `supply.gaps()` reports `supply_reading_unapplied` for a
row with `move: true` and `supply_reading_stale` for a declared pin whose current version is absent. A reading
written before the moves records both, so `mise run supply:write` runs last, and
`tests/quality/test_supply.py::test_the_repository_reading_holds` is the check that it ran: that test compares the
recorded reading with the declarations and every active Change's creation, and fails with
`supply_reading_predates` while the reading is provably older than this Change (D8).

**D5 — Renovate moves in this Change, because the close refresh cannot archive past it.** The live read reports
`renovatebot/renovate 45.24.7 -> 45.25.2` due. Leaving it due would record an unapplied move and fail the reading
check, which is the requirement working as written. `dependencies:check` runs the validator inside the pinned image
with `--pull=never`, so the new image is pulled before that command rather than during it.

**D6 — The lock moves by its own command.** `mise run fix` runs `uv lock`, which applies the declared age inside
the resolver. Hand-editing `.config/mise/mise.lock` or `uv.lock` would put a move outside the age it must pass.

**D7 — Local acceptance before hosted.** `mise run release` builds and verifies a native asset on the moved
runtime, which is where `_assert_release_runtime` and the bundle's own verification meet the new interpreter. The
GitLab `dev` pipeline's `verify-performance-accepted` is the hosted acceptance; the build is heavy under the host
rules and runs as the child of one `ethos host run` ticket.

**D8 — The predates check compares instants, not dates, because a Change dates itself by a bare local day.**
`active_changes()` reads `created:` out of `.openspec.yaml` as a `date`, and `supply.write()` records `read_at`
as an aware UTC instant. `supply.gaps()` compared `when(read_at).date()` with that date, so the check demanded a
reading dated on or after the Change's **UTC** date. For a Change opened between 00:00 and 08:00 at UTC+08 the
UTC date is still the day before, so the check required a reading from the future: the reading written at
2026-12-10T19:26:44Z reported `supply_reading_predates:python-3-14-11:…` against a Change created 2026-12-11.
The check now reports the gap only when the reading is earlier than the creation's earliest possible instant —
the start of that day at UTC+14, the furthest-ahead zone — and reads a `read_at` with no offset as UTC rather
than raising. Both directions are pinned in `tests/quality/test_supply.py`: the reading at
2026-12-10T19:26:44Z against `created: 2026-12-11` yields no gap, and the reading at 2026-12-10T00:00:00Z still
yields `supply_reading_predates`. The fix is inside this Change because the gate it blocks is this Change's own
close.

## Risks / Trade-offs

**R1 — The age is a declaration, not a gate, and this Change crossed it on the owner's word.**
`tools/quality/release_age.py` checks each resolver's own setting, not a pin's version, so no local gate refuses a
pin moved before its release age. uv 0.13.14's line is 2026-12-11T15:17:38Z; told that line and what crossing it
costs, the owner answered 「不等 age」 at 2026-12-11T05:11 CST (2026-12-10T21:11Z), so the pin moved about 18 hours
early. The record keeps it: `docs/evidence/supply-reading.json` writes the `uv` row with `current` 0.13.14 and
`admitted` 0.13.13, which is what a pin ahead of its age looks like, and `supply.gaps()` reads it as held rather
than as a move it did not apply. Nothing in this Change claims the release had aged.

**R2 — The interpreter changes for every release job, and the asset's bytes change.** A native asset built on
3.14.11 is not byte-comparable with 8.0.5's. Acceptance is the local release build and the hosted `dev` pipeline,
not a comparison with the previous asset.

**R3 — "3.14.11 everywhere" would misread this Change.** The supported line stays `3.14`
(`.config/ci/python-versions`), `requires-python` stays `>=3.14,<3.15`, and `verify-python` still installs the
line `3.14` from python-build-standalone — which now resolves to 3.14.11 too, but by the download path this Change
does not pin.

**R4 — A hold's reason can expire without any check noticing.** The `python` hold said uv cannot install 3.14.11
for `linux-aarch64`; python-build-standalone has published that build since release 20261210, and `supply.gaps()`
can only check that a hold names a declared pin, carries a reason and is recorded — never that the reason is still
true. A person reads the reason at each close refresh. Recorded as a known limit; not fixed here.

**R5 — The reading's layout still needs one hand-run formatter pass.** `supply.write()` writes one-space JSON
(`json.dumps(..., indent=1)`), the committed file is Prettier's two-space layout, and
`tools/quality/governance.py` builds its formatter sets from `.md`, `.yaml`, `.yml` and `.toml`, so no declared
fix step owns `.json`. The rewrite therefore
takes one explicit pass, and the formatter ownership stays a separate Change.

**R6 — The relaxed check could hide a genuinely stale reading.** A reading written on the previous local day is
now accepted for a Change created today, which is the honest reading of a bare `created:` date: nothing in the
file says the local day a Change was opened in. The bound is the earliest instant its date can name, so a reading
is refused only when it is earlier in every zone. The residual case is a hand-written reading with an offset that
lies about when it was taken; `read_at` is checked against no clock, so the record is as honest as the run that
wrote it, as R1 already says of the age.

## Review

An independent reviewer read the whole Change at `d516c448` (`7c12e459..d516c448`) with no earlier sight of it, and
found nothing that blocks. Its four findings, each answered here or in the tree:

1. Task 3.3's done-condition claimed every `held` row was one this Change names. `supply.py:_row` marks a row `held`
   when `admitted` is absent or below `newest`, which is the reader's own waiting state, not a `[hold]` entry, and
   seven rows carry it. The task now says what `held` means and names the `uv` row as the one this Change explains.
2. `test_a_reading_without_a_zone_is_read_as_utc` asserted no gap where there was no active Change, so the zone
   branch never ran: it passed with the branch deleted. Measured both ways in this lane — the test with no Change
   passes with `replace(tzinfo=dt.UTC)` deleted, and with a Change created 2026-12-11 and a reading of
   2026-12-10T19:26:44 it raises `TypeError: can't compare offset-naive and offset-aware datetimes` without it. The
   test now creates that Change.
3. The "supply reading, live" row attributed `uv` newest `0.13.13` to the 18:57:52Z run; withdrawn above, because
   the value came from the 13:35:33Z reading and `report` prints no `newest`.
4. R5 cited `tools/quality/supply.py:376-385`; this Change's own lines moved the writer, so R5 now names the function
   rather than a line range.
