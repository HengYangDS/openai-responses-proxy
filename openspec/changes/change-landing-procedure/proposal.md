## Why

The landing procedure that this repository actually uses had drifted from what its documents say. Two costs came from
the drift on 2026-12-02:

- The session ran the full `mise run check` before every proof. That check repeats the proof's own Python gates: its
  `coverage`, `tests-3.13` and `tests-3.14` sessions are the `python-matrix` gate, and its `quality` session is the
  `python-quality` gate. One lane paid 11 minutes of check plus about 17 minutes of queue wait for it.
- GitHub `dev` refuses a push until a pull request's `Admission` check has passed, but `dev` was pushed first anyway.
  On the Keep a Changelog Change the push failed for that reason, and the run had to be re-run.

CONTRIBUTING describes `mise run check` as the verification command and says nothing about the pre-queue gates, the
dependency-policy check, or the order of the two Forges. A reader of the repository cannot reproduce how a Change
lands.

## What Changes

- `CONTRIBUTING.md` states the landing procedure: the gates of seconds and the dependency-policy check before a ticket,
  the proof as the complete product proof, and the two Forges' rounds started together with GitHub `dev` published only
  after the pull request's `Admission`.
- `openspec/config.yaml` carries the same rule for a Change's tasks, so that a Change plans work before the ticket and
  names the hosted checks it waits for.

No behavior of the installed product changes. No gate is weakened: the proof still runs every product gate, and both
Forges still run their hosted verification.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: a Change reaches the Forges through one stated procedure that runs each check once, in an order
  that lets a failure end it early.

## Impact

- `CONTRIBUTING.md`, `openspec/config.yaml`.
- The session scripts in `build/runtime/work/issuer-boundary-design/scripts/` implement it. They are not tracked
  source; this Change records the procedure they follow.
