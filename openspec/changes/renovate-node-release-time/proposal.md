## Why

The repository holds every release for 24 hours plus Renovate's buffer, and Renovate's candidate calculation is what
enforces that hold for a proposal. One datasource it selects here dates a release by a day instead of a time:
`node-version` reads nodejs.org's `index.json`, whose entries carry a date, which Renovate turns into midnight UTC
of that day. The policy declares `minimumReleaseAgeBehaviour: "timestamp-required"`, which holds a release whose
registry publishes no time; a day is not missing, so the hold reads from a day boundary instead of the publication.

On 2026-12-09 the close refresh of `lifecycle-failure-injection` admitted Node 26.15.0 at its reading of
2026-12-09T15:30:16Z. The publisher's GitHub release `v26.15.0` was published at 2026-12-09T08:56:45Z, and the
policy's own line for it was 2026-12-10T09:26:45Z, so the pin was taken about 17.5 hours before the hold it was
meant to pass. The move passed the review of that Change and is not reverted here: it is past its true line now, and
this Change fixes the cause rather than the instance.

## What Changes

- `.config/checks/renovate/renovate.json5` gains one package rule: a `node-version` lookup goes to the GitHub
  releases of `nodejs/node`, under the versioning the Mise manager selects for the `node` tool.
- `tests/forge/test_dependency_proposals.py` gains a regression that fails while a pinned toolchain's release age is
  read from a datasource that dates a release by a day.
- `docs/governance/release-and-change-policy.md` states the rule beside the release age.
- The `release-governance` requirement `Dependency updates follow release age and kind` says a release's age runs
  from its publisher's publication time, with a scenario for a datasource that dates a release earlier than that.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-governance`: `Dependency updates follow release age and kind` measures each release's age from its
  publisher's release record.

## Impact

The proposal policy, one test, one document and one requirement. No pin moves and no product behavior changes, so
the declared age, the admission rules and every input stay as they are.

- **Authority boundary:** Mise's `minimum_release_age` stays the one declaration of the age; this Change moves where
  one datasource reads a release's time, not how long a release is held, and the paths that the release-age check
  admits are unchanged.
- **Non-goals:** Mise's own release-age filter, which reads its metadata by its own rules; a Go pin, which the
  repository does not hold; and the pin that the earlier read admitted, which stays where it is.
