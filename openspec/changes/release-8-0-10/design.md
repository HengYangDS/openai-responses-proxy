# Design

## Context

`v8.0.9` is `3720b7ff`; `dev` is `acc9444f`, eight commits and one archived
Change later. `relay-hygiene-followup` changed `relay/responses.py` and
`relay/exchange.py`, so this release ships proxy behaviour as well as the close
supply refresh.

| Pin                    | Now     | Take    | Source                                | Ships                      |
| ---------------------- | ------- | ------- | ------------------------------------- | -------------------------- |
| `filelock`             | 4.5.3   | 4.6.1   | `pyproject.toml [project]`            | yes, frozen into the asset |
| `pyyaml`               | 6.0.4   | 6.0.5   | `pyproject.toml [quality]`            | no, quality tooling        |
| `prettier`             | 3.10.2  | 3.10.3  | `package.json`                        | no, formatting             |
| renovatebot/renovate   | 45.32.4 | 45.35.2 | `mise vars.renovate_image`            | no, config checks only     |
| `jdx/mise-action`      | 5.6.0   | 5.6.1   | `.config/ci/graph/toolchains.cue`     | no, GitHub CI              |
| uv lock, three entries | —       | latest  | `uv lock --upgrade` under its own age | no, through Nox            |

The three uv lock entries are `platformdirs` 4.15.1, `python-discovery` 1.9.14
and `virtualenv` 21.18.1, as `uv lock --upgrade --dry-run` reported on this head.

## Goals / Non-Goals

**Goals:** a release that ships `relay-hygiene-followup`, takes exactly the moves
the age admits, records both, and proves the payload like every release before it.

**Non-Goals:** the three rows the reader holds; `HengYangDS/ethos`, which moves by
its own rule; Python 3.15, outside the declared range; the architecture document
that names a non-existent `relay/wire_recovery.py`, which predates this release
and belongs to a documentation Change.

## Decisions

### D1. One Change for the release and its close supply refresh

8.0.7, 8.0.8 and 8.0.9 did the same: the release head reads the supply, takes
what the age admits, and records the reading, so the tag names a tree whose pins
are all within the age rule.

### D2. Images and actions are pinned by what the registry resolves

The Renovate image moves by its registry digest,
`sha256:180e4b004327273361388434e62b916fc8555e8041ff5ec1a997df9b2a9cccdb`, and
`jdx/mise-action` by the commit its `v5.6.1` tag names,
`ea69a564b0fc6275e517b0f8e00bb1c5cb3cbedd`, each read on 2026-12-16; the tag stays
in the trailing comment, as the pins already do. `toolchains.cue` projects the
action into `.github/workflows/verify.yml`, so the workflow moves through
`tools.ci.project --write`, never by hand.

### D3. The predecessor fixture runs before publication

A `VERSION` change requires it: the fixture admits the previously published
asset as the predecessor of the new one. It runs locally against the downloaded
8.0.9 bundle and its signature, with the release-asset anchor.

### D4. The reading is rewritten last

`mise run supply:write` writes `docs/evidence/supply-reading.json` after every
move, so the offline check reads a tree that already holds the versions it names.

## Risks / Trade-offs

- [a client that sends a large body to a cooling origin no longer reads the
  refusal] → the refusal is written before the body is read and closes the
  connection; `relay-hygiene-followup` measured it on loopback with a 4 MiB body
  sent in full and announced but withheld, and both clients read the full 503.
  A client across a real network is not measured.
- [a dashboard reading `responses_received` or the sanitization counters sees a
  drop during a cooldown] → the drop is the refusals no longer counted there;
  `provider_unavailable_cooldown_hits` and `provider_rate_limit_cooldown_hits`
  still count every refusal, and the Changelog states the move.
- [a held version is taken by mistake] → the reader is the only statement of the
  age, and its reading is recorded and re-read before the archive.
- [the model catalog was refused during a cooldown in this Change's first cut] →
  an independent review found it contradicted the accepted requirement that the
  cooldown not block another resource; the source Change
  `review-forward-fix-8-0-10` restored 8.0.9's behaviour, which relays the
  catalog during a cooldown, and `tests/relay/test_cooldown_admission.py` pins it.

## The independent review

One fresh session reviewed the whole Change and returned `changes-required` with
five findings; each is answered in code, in tests, or here.

1. Moving the cooldown ahead of the route split made the model catalog refuse
   during a cooldown, against the accepted requirement that it not block another
   resource. Answered in code by `review-forward-fix-8-0-10`, and this Change's
   Changelog no longer states the refusal.
2. The sanitization half of the task record cited a counter that does not witness
   the sanitizer: the three `*_stripped` counters are declared at zero, so their
   presence proves nothing. Answered by asserting the refusal's own log line and
   the absence of the sanitization event.
3. The specification holds an unqualified "Each request SHALL check its upstream
   origin's cooldown before remote I/O" beside the Responses-scoped requirement.
   8.0.9 met the same counterexample; naming the catalog there is a later spec
   Change, recorded in `review-forward-fix-8-0-10`'s D1.
4. The catalog test exercised the gate through a memory handler rather than the
   listener. Answered: it now runs through `running_proxy` and the real request
   path.
5. The task record claimed a sanitization witness the code did not provide.
   Answered: task 2.2 names the log line.
