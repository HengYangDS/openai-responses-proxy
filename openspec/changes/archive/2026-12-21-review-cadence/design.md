# Design

## Context

Plan P7 left one open item to the owner: a short note in `CONTRIBUTING.md` when
the whole-repository review by ponytail and open-code-review is to repeat. The
owner asked for it. The review of 2026-12-17 ran both tools as read-only
reports over the repository at one commit and fed plan P0–P7.

`CONTRIBUTING.md` owns the per-Change review checklist and the release steps;
it states no whole-repository review. The storage rule for the review's output
already exists in `docs/governance/evidence-policy.md` (the "Whole-repository
review output" row).

## Goals / Non-Goals

**Goals:** one short section states when the review runs, which two tools run
with the scan command, where the output goes, and how each finding is answered.

**Non-Goals:** a scheduled task, a hook, a check, a new ledger of past reviews,
or a change to the independent review that every code Change already gets.

## Decisions

### D1. One review before every release that raises the major or minor version

Each release that raises the major or minor version of `VERSION` is preceded by
one whole-repository review over the head the release is built from; the owner
can also ask for one at any time. The release Change's proposal names the
review and where its findings were answered, so the previous such release
Change is where a reader sees the last review.

### D2. Two read-only tools

The ponytail audit (the installed `ponytail-audit` procedure) gives a
whole-repository report; open-code-review gives line-level findings with
`openspec/changes/archive/**` excluded. `CONTRIBUTING.md` owns the exact
`ocr scan` command and the note that a scan can end `aborted` without writing
`scan.json`, keeping its comments in the same directory instead. Neither tool
changes code.

### D3. Findings are answered in Changes; the evidence policy owns storage

Each finding is answered the way the 12-17 findings were: a diagnosed gap is
fixed in a Change with a focused test, a declined finding becomes a decision
with its reason in that Change's design, and a wrong finding is withdrawn with
its evidence in that same design. The section names the output directory and
points to the evidence policy row for its retention without restating that rule.

## Risks / Trade-offs

- A review takes time: the 2026-12-17 ocr scan ran 44 minutes and ended
  `aborted`; the ponytail pass's time was not measured. One review per major or
  minor release keeps that cost off patch releases; the owner can ask sooner.
- open-code-review is a host tool that no repository declaration installs, and
  its `ocr scan` flags belong to the installed version; if they change, the
  command in `CONTRIBUTING.md` fails visibly and is corrected in the Change that
  meets it.

## Review outcome

Independent review of `b1c460de..84c3acd` by a fresh read-only reviewer on a
`/tmp` clone returned `request-changes` with two Important and eight Minor
findings. All ten are answered in this answering commit:

- **Important — the proposal said no supply change while the diff moves the
  lock and the reading.** The proposal names the close supply refresh in What
  Changes and Impact, marks the Change not breaking and names what is out of
  scope.
- **Important — "the last whole-repository review" had no lookup.** D1 and the
  section now say one review precedes every release that raises the major or
  minor version, and the release Change's proposal names it; the previous such
  release Change is where a reader sees the last one.
- **Minor — a major release lowers the minor component.** All three places say
  major or minor.
- **Minor — "release candidate commit" is not a repository term.** All three
  places say the head the release is built from.
- **Minor — a withdrawn finding named no owner.** It is withdrawn with its
  evidence in the design of the Change that answered it.
- **Minor — task 1.1 was unticked while met, and task 2.1 named a session by
  description.** Task 1.1 is ticked with `a9597317`; task 2.1 names
  `nox -s governance`.
- **Minor — the fence was bare.** The section uses a `bash` fence like the
  other shell fences in `CONTRIBUTING.md`.
- **Minor — "a review costs hours" had no measurement.** The risk cites the
  measured 44-minute `ocr scan` and says the ponytail pass's time was not
  measured.
- **Minor — the design repeated the command and the evidence-policy row.** D2
  and D3 now point to their owners instead of copying them.
- **Minor — the command depends on an unpinned host tool.** The section says
  open-code-review is installed on the host and `ocr --version` names it; the
  risk records that dependency.

Re-check of `84c3acd..5a5a6dc` by the same reviewer: all ten findings
resolved, no new Critical or Important issue, one optional Minor that
`CONTRIBUTING.md` did not point a reader to the previous release Change's
proposal. Applied in `d9c90bc`; verdict `approve-with-minor`.
