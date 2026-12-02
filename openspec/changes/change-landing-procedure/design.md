## Context

`CONTRIBUTING.md` names `mise run check` as the repository's verification command. It does not describe what a Change
runs before it reaches a Forge, in what order, or which hosted checks gate the second Forge.

Facts measured on 2026-12-01 and 2026-12-02:

- **The check repeats the proof.** `.ethos/profile.toml` sets `python-quality` to `nox -s quality` and `python-matrix`
  to `nox -s coverage tests-3.13 tests-3.14`; `noxfile.py`'s `full` session notifies `governance`, `quality`,
  `coverage`, `tests-3.13` and `tests-3.14`. So a full check and a full proof run the same five sessions, and only the
  proof's own gates also read the results. On 2026-12-01 one lane spent 11 minutes on the check and 17 minutes queued.
- **GitHub refuses `dev` before a pull request's `Admission`.** On 2026-12-02 the `dev` push of `dc0600f5` failed: its
  macOS native-asset job was cancelled at its 20-minute limit (`verify.yml` line 315), the branch proof refused for
  the missing job, and `Admission` failed with `VERIFY_RESULT=abandoned`. The same head had passed the same job on the
  pull request in 8 minutes. The order, not the code, was the problem: the pull request must pass first.
- **The gates of seconds are not in the documents.** The session runs governance, the prose gate with its codespell
  pass, spelling, the Nox quality session and ETHOS readiness before it queues a ticket. Each of the last four first
  appeared as a failure inside a ticket in November.

## Goals / Non-Goals

**Goals:**

- One stated procedure, the one the repository actually uses, with each check run once.
- A Change's tasks plan work before the ticket and name the hosted checks it waits for.

**Non-Goals:**

- Weaken any gate. The proof runs every product gate, and both Forges run their hosted verification.
- Move ETHOS's gate list into this repository. That list is ETHOS's, and it changes with ETHOS releases.
- Track the session's own scripts as source.

## Decisions

### D1. The proof is the complete product proof; the pre-queue holds only the gates of seconds

Before a ticket: the gates that take seconds (formatting, prose, spelling, the Nox quality session, ETHOS readiness)
and `mise run dependencies:check` when the Change touches a dependency input. Then the full proof under one ticket.

The full check adds nothing the proof does not run, so a Change no longer runs it. A maintainer who wants the check as
a single command still has it: `mise run check` remains the documented command for a whole-tree verification outside a
Change.

Alternative considered: keep the check and skip the proof's own gates. Rejected, because the proof's gates produce the
attestation the Landing and archiving steps read.

### D2. Both Forges' rounds start together; GitHub `dev` waits for `Admission`

After local `dev` names the proved head, the GitLab `dev` push starts under its host ticket and the GitHub proposal is
published at the same time. GitHub `dev` is pushed once the pull request's `Admission` passes on that head. The
GitLab round and the GitHub proposal round then overlap, and neither Forge waits for the other's completion.

The GitLab ticket runs as a launchd Interactive job, so it holds until its pipeline's last job ends even if the desktop
app that started it exits. That form was measured on 2026-12-02: the ticket held from 17:55:39 to 18:07:56 and the
pipeline succeeded.

### D3. The rule goes to the native owner of each statement

CONTRIBUTING owns what a contributor does. `openspec/config.yaml`'s task rules own what a Change's tasks say. Neither
repeats the other's text.

## Risks / Trade-offs

- **A gate that only the check runs could be missed.** The check's sessions are the proof's gates, read from
  `.ethos/profile.toml` and `noxfile.py` above. If a later Change adds a session to one and not the other, a test that
  compares the two lists fails; this Change relies on the profile and the noxfile as they are today, and a test binds
  the two only where it already exists.
- **A launchd job outlives the app.** Its plist carries the head's short id, and the script unloads it and removes the
  plist when the ticket reports its release. A job left unloaded-but-failed is visible in `launchctl print`.
