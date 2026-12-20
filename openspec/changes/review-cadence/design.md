# Design

## Context

Plan P7 left one open item to the owner: a short note in `CONTRIBUTING.md` when
the whole-repository review by ponytail and open-code-review is to repeat. The
owner asked for it. The review of 2026-12-17 ran both tools as read-only
reports over the repository at one commit and fed plan P0–P7.

The storage rule already exists: the "Whole-repository review output" row of
`docs/governance/evidence-policy.md` owns `build/evidence/<review>-<yyyymmdd>/`,
one directory per review, removed once its findings are answered.
`CONTRIBUTING.md` owns the per-Change review checklist and the release steps;
it states no whole-repository review.

## Goals / Non-Goals

**Goals:** one short section states when the whole-repository review is due,
which two tools run and the scan command, where the output goes, and how each
finding is answered.

**Non-Goals:** a scheduled task, a hook, a check, a new ledger of past reviews,
or a change to the independent review that every code Change already gets.

## Decisions

### D1. Due before the release that raises the minor version

The review runs before the first release that raises the minor version of
`VERSION` since the previous review. `VERSION` and the release Changes are the
existing record: the release Change that a review precedes names the review and
where its findings were answered, so the next one finds whether one has run
since the last minor release. The owner can also ask for one at any time.

### D2. Two read-only tools, with the scan command

- The ponytail audit (the installed `ponytail-audit` procedure): a
  whole-repository report read at the release candidate commit.
- open-code-review:
  ```
  ocr scan --exclude 'openspec/changes/archive/**' --format json --audience agent --timeout 120 -o build/evidence/<review>-<yyyymmdd>/scan.json
  ```

  The 2026-12-17 scan ended `aborted` without writing `scan.json`; its comments
  were saved in the same directory. The note says so.

Neither tool changes code.

### D3. Findings are answered in Changes; the evidence policy owns storage

Each finding is answered the way the 12-17 findings were: a diagnosed gap is
fixed in a Change with a focused test, and a finding that is declined is
recorded as a decision with its reason in that Change's design; a wrong finding
is withdrawn with its evidence. The section names
`build/evidence/<review>-<yyyymmdd>/` as the output directory and points to the
evidence policy for its retention, without restating that rule.

## Risks / Trade-offs

- A review costs hours (the 12-17 ponytail pass and the ocr scan, which ran 44
  minutes before it aborted). Keying it to the minor version keeps the cost off
  patch releases; the owner can ask sooner.
- `ocr scan` flags belong to the installed tool; if they change, the command in
  `CONTRIBUTING.md` fails visibly and is corrected in the Change that meets it.
