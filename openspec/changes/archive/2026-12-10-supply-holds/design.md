# Design

## Context

`tools/quality/supply.py` reads every declared pin from the file that owns it, resolves each published release,
takes the age from Mise's `minimum_release_age` plus Renovate's buffer, and reports, writes or checks a reading at
`docs/evidence/supply-reading.json`. `release-governance` requires every Change to act on that reading at its close,
and `supply-refresh-dec10` landed the command and the moves it found — except one.

The runtime move to Python 3.14.11 stops in the repository's own release jobs. The GitLab performance job refuses
it, and the two facts behind that were read in this lane: the pinned uv image ships 3.14.10, and uv cannot install
3.14.11 for `linux-aarch64` at all. The release jobs take their interpreter from that image, and the session that
packs the product checks it against `.config/mise/python-release`. So the repository must be able to declare a pin
it means to leave alone, with the reason, or the close refresh forces a move that cannot run.

## Goals / Non-Goals

**Goals:**

- A declared hold names one pin and the reason the platform cannot run its admitted release.
- The reader applies holds, so a held pin reports no due move and the reading stays honest.
- A hold that names no declared pin, or gives no reason, is a gap.
- Python returns to 3.14.10, and the reading is rewritten with no due move.

**Non-Goals:**

- A hold that expires by itself. A date would hide the moment the platform can run the release; removing the
  declaration is the act that lets the pin move.
- Holding a lock. A lock's rows already report what the lock would do, and a lock is not a declared pin.
- Relaxing the session's check that its interpreter is the declared release runtime.

## Decisions

**D1: The hold is declared in `.config/checks/supply/policy.toml`.**

ETHOS refuses a non-policy file in that directory (`repository_paradigm_configuration_carrier`, read when the
reading was first placed) and names `policy.toml` as the one file it may hold. The hold is policy: it says which
pin the repository means to leave where it is, and why.

**D2: A hold is exact and one-way.**

It names one declared pin and carries a reason. The reader matches it against the pins its declarations own, so a
renamed pin leaves the hold unmatched and reported. While the hold stands, the row records the admitted release and
the reason rather than a move; when it is removed, the next reading moves the pin.

**D3: Unknown pins and empty reasons are gaps.**

`supply_hold_unknown:<pin>` and `supply_hold_reason_missing:<pin>` join the check, so a hold cannot outlive the pin
it names or lose the reason that justifies it.

**D4: Python returns to 3.14.10 everywhere it moved.**

`[tools]`, `mise.lock`, the release image digest in `toolchains.cue` and the Changelog return together, as they moved
together: a partial return fails the session's own runtime check.

## Risks / Trade-offs

- **A hold can outlive its reason.** The reading still shows the held row with the reason, and the gap refuses a hold
  whose pin no longer exists; a person clears it. Accepted: the alternative is a date that expires silently and lets
  an unrunnable move through.
- **The hold is local policy, not a platform probe.** It records what was read when it was written, not what is true
  now; the reader still fetches every registry. Accepted: probing the CI image from the reader would make the
  reading depend on a registry the repository does not own.
- **Python stays one patch behind.** The pin holds until a uv image carries 3.14.11; the Changelog and the reading
  name that condition.

## Migration Plan

No migration. The runtime returns to the patch it ran before, and the hold names the release it holds.

## Open Questions

None.
