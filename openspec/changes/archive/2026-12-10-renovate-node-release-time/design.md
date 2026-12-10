# Design

## Context

Renovate selects a datasource for each extracted dependency. The Mise manager selects `node-version` for the `node`
tool pin, and that datasource reads nodejs.org's `index.json`, where each release carries a `date` — a calendar day
without a time. Renovate converts that value to a timestamp, so the release appears published at midnight UTC of the
day the publisher's own record places hours later.

The policy holds every release for `minimumReleaseAge` with `minimumReleaseAgeBehaviour: "timestamp-required"`. That
behavior holds a release whose datasource returns no time; a day converted to midnight is not that case, so the hold
runs from the day boundary. The strict internal filter then admits the release as soon as that boundary plus the age
and Renovate's 30-minute buffer have passed.

The repository pins one toolchain through a datasource of this kind: `node`. Go's `golang-version` datasource dates a
release the same way, but the repository holds no Go pin, and its Mise manager already reads Go from the publisher's
tags, so no rule is needed for it here.

## Goals / Non-Goals

**Goals:**

- A toolchain release's age runs from its publisher's publication time, not from a day boundary.
- The rule is declared once, beside the manager that selects the datasource, and a repository check fails if a
  pinned toolchain reads its age from a day-dated datasource again.
- The declared age, the admission rules and every pin stay unchanged.

**Non-Goals:**

- Mise's own release-age filter, which reads its registry metadata by its own rules and is outside this policy.
- Datasources other than the one the repository's pins can reach; a pin that arrives later gets its own rule then.
- Reverting the pin that the earlier read admitted. It is past its true line, and reverting it would test the
  datasource, not the repository's supply.

## Decisions

**D1: The rule matches the datasource, not the dependency name, and overrides both the datasource and its package
name.**

```json5
{
  matchDatasources: ["node-version"],
  overrideDatasource: "github-releases",
  overridePackageName: "nodejs/node",
}
```

The datasource is the owner of the fact that is wrong: any pin that the Mise manager reads as `node-version` inherits
the defect, whatever it is called, and a rule keyed by `matchDepNames: ["node"]` would miss a second such pin while
also catching the same name in another manager. `overridePackageName` is required because the two datasources name
their package differently: `node-version` reads `node`, and `github-releases` reads a repository.

The rule sets no versioning. `overrideDatasource` replaces where versions come from; the versioning stays the one the
manager selected for the pin, which is `node`, so the odd/even release line and the `v` tag prefix keep their meaning.

Alternatives:

- `github-tags` with `golang/go`-style `extractVersion`. A tag carries no timestamp at all, so its age would have to
  come from the commit date of the tagged commit, which is not the publication time and can predate it. `github-releases`
  carries `published_at`, which is the fact being measured.
- Raising the age for Node to cover a day of error. That weakens every release to repair one datasource, and the
  error is not a constant: it depends on the hour of the publication.
- Reading the release time in a repository script and passing it as a pin. That moves the decision out of the policy
  that enforces it, and the proposal run would then hold two authorities for one fact.

**D2: The regression reads the pins, not a list of datasources.**

The test names the day-dated datasource and the override it needs, and requires that override only while the
corresponding tool is pinned in `.config/mise/config.toml`. Keyed that way, it fails today, it keeps failing if the
rule is removed, and it stays silent for a toolchain the repository does not pin, so admitting a Go pin later is a
test failure that names the rule to add rather than a rule that guards nothing today.

**D3: The rule is stated where the age is declared and where the age is specified.**

`docs/governance/release-and-change-policy.md` owns the operator's account of the age; the `release-governance`
requirement owns the contract. A scenario at that requirement, naming a datasource that dates a release by a day,
is what the regression cites, so neither the document nor the test states a rule the contract does not hold.

## Risks / Trade-offs

- **A second source of failures in the proposal run.** `github-releases` reads through GitHub's GraphQL API where
  `node-version` read a static file on nodejs.org, so a GitHub outage, a rate limit or a run without a GitHub
  credential now holds a Node proposal. That API serves no anonymous quota (a local dry run read `0 / 0`), and the
  policy already reads `github-releases` for uv, gitleaks, lychee and actionlint, so the requirement is not new: the
  maintenance run that holds the credential reads Node as it reads those, and a run without one holds them all. A
  held proposal is the policy's own behavior for a release whose time it cannot read, so the cost falls on timeliness
  and not on correctness.
- **The two sources can disagree.** If the publisher's release record and its index file disagree about a release,
  the policy now follows the release record. That is the repair's intent: the release record is where the publisher
  states the publication time.
- **The rule can outlive its cause.** If Renovate later gives `node-version` a real time, the override stays and
  reads the same fact from another source. It costs one lookup and changes no decision, so it is left in place and
  the test keeps it.
- **A day-dated datasource added later.** The requirement and the test fail only for a datasource the test names.
  A manager that arrives with a third day-dated datasource needs its entry written then; the scenario in the
  requirement is what makes that part of admitting the pin.

## Migration Plan

No migration. The policy takes effect at the next proposal run; nothing deployed, pinned or released changes with
this Change.

## Open Questions

None.
