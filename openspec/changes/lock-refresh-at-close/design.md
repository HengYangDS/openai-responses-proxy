# Design

## Context

The repository declares one release age, `minimum_release_age = "24h"` in
`.config/mise/config.toml`, and `mise run fix` fills each package manager's own
setting from it: `exclude-newer = "24 hours"` in `.config/mise/uv.toml` and
`min-release-age=1` in `.config/npm/npmrc`. A pin that a manifest or a
declaration names moves at the close by a reading of its newest stable release
past the age plus Renovate's 30-minute buffer. A package that only a lock pins
gets no Renovate proposal, and the policy says that a lock refresh moves it, but
the close names no lock refresh. The refresh before 8.0.4 therefore read the
pins alone and left both locks behind. The next close, `publication-inputs-doc`,
dry-ran both: uv's dry run showed its move, but npm 12 reported
`npm update --package-lock-only --dry-run` as up to date while the same command
without `--dry-run`, run in this Change's lane, moved sixteen packages that had
passed the age a day earlier.

## Goals / Non-Goals

**Goals:** a change's close moves the packages that only a lock pins, at the
release age that their package manager applies, and the rule says so in each
place that states the close.

**Non-Goals:** a new task or gate, a change to the declared age, or a change to
what Renovate proposes.

## Decisions

### D1. Name the two package-manager commands

The close runs `uv lock --upgrade` and `npm update --package-lock-only`. Each is
the package manager's own refresh, and each applies the age that `mise run fix`
filled, so the rule adds no second statement of the age. A wrapper task would be
one more thing to keep in step with them for two commands; if the close later
gains more lock-like inputs, a task in `.config/mise/config.toml` is where it
would join.

### D2. The package managers' age, not Renovate's buffer

The 30-minute buffer exists so that a hand refresh and a Renovate proposal agree
on what has passed. Lock-only packages get no proposal, so there is nothing for
the lock refresh to agree with, and the policy already lets uv and npm apply the
age themselves.

### D3. No check that fails on an admissible lock move

A check would need the network and the clock, so the same commit would pass one
hour and fail the next. The close is a procedure step, as the pin reading is.

### D4. Read the lock's diff, not a dry run

The refresh runs for real in the lane, whose commits are reviewed and proved
before they land, and what moved is read from each lock's own diff. npm's dry
run of a lock-only update reported nothing, so the rule names that limit rather
than leaving a dry run as the evidence.

### D5. Change each statement of the close

The policy paragraph, the source-only close order in `CONTRIBUTING.md` and the
`release-governance` scenario each state what the close does. All three change
together, so none of them describes a close without the locks.

## Risks / Trade-offs

- [A refresh moves a lock-only package with a breaking change] → the archived
  head carries the move, and its full proof runs the suites over it before it
  lands.
