# Changelog

This file records every notable change to the proxy. The format follows
[Keep a Changelog](https://keepachangelog.com/), and versions follow
[Semantic Versioning](https://semver.org/). GitHub keeps the signed tags and
Releases that a product version publishes; a second peer would project the same
bundle and would never become another install source.

## [Unreleased]

### Changed

- Move the ETHOS pin to 0.3.0-beta.4 (`rebind-ethos-0-3-0-beta-4`), the release with the
  `document-role-home` obligation, the default forge template set and the `style` commit type;
  the runtime rebinds to 0.3.0-beta.4.
- Move the ETHOS pin to 0.3.0-beta.3 (`rebind-ethos-0-3-0-beta-3`), the release with the
  change-scope gate fix, the rebuilt-tag publication fix and the rule-derived selection reasons;
  the runtime rebinds to 0.3.0-beta.3.
- Move the host-managed toolchain pins to their admitted releases: `node` 26.15.1, `uv` 0.14.0, `cue`
  0.18.1, the Renovate image 45.54.6, `jdx/mise-action` v5.7.0 and `jdx/mise` 2026.12.19.
- Move the ETHOS pin to 0.3.0-beta.1, the first 0.3.0 pre-release, and take its shared design rule on
  derived measures and protected outcomes into `openspec/config.yaml`; the runtime rebinds to 0.3.0-beta.1.
- Refresh the declared supply at this Change's close: `nox` to 2026.12.24, `tar` to 8.2.1 and `chardet` to
  2.2.2.
- Move the runtime dependency `cyclopts` to 5.10.0; it is frozen into the native asset.
- The Forge guide reruns a run whose failed or cancelled jobs were all hosted jobs that no runner acquired
  under the owner's standing agreement of 2026-12-24: the run and each rerun are reported to the owner, with at
  least 30 minutes between reruns, and a job a runner took ends the reruns as a verdict.

### Security

- Clear the high npm advisories in `tar` that `@fission-ai/openspec` 2.4.2 reaches through `skills` 1.10.1: an
  `overrides` entry pins `skills` to 1.12.2, which declares `tar` `^8.1.5`, and the lock resolves `tar` 8.2.0.
  `npm audit` reports no vulnerability. The override is removed when an OpenSpec release declares `skills` 1.11.0
  or later.

## [8.0.13] - 2026-12-24

### Changed

- Move ETHOS to 0.2.0-beta.18, the first release that reports screen writes outside the `[screen] modules` declared
  in `.ethos/profile.toml`. The profile declares `src/openai_responses_proxy/cli/presentation.py`, the module that
  renders the commands' screen output; the stderr mirror in `relay/operational_log.py` and the handoff control
  channel in `serving/handoff/transaction.py` are not command screen output. The report names no screen gap. The
  owner waived the 24-hour release age for this pin; the release age itself is unchanged. The nineteen
  report-only paradigm gaps that report names are answered in the next entry.
- Answer the nineteen report-only paradigm gaps ETHOS 0.2.0-beta.18 reports. The six decision records write
  their front matter in the paradigm order and carry the day as `date:`. Five test files state their checks as
  positive contracts or declared refused-input sets. The GitHub pipeline gains a `repository-proof` job that
  runs the ETHOS full proof and joins the branch-proof requirement list. npm's release age is filled in both the
  Mise environment and its configuration file from the one declaration.
- Move ETHOS to 0.2.0, its first stable release, and exempt ETHOS from the 24-hour release age: Mise's own
  `minimum_release_age_excludes` names it, and the supply reading follows that list. Every other pin keeps the
  age, and an ETHOS move no longer needs a waiver.
- Refresh the supply at this close: OpenSpec 2.4.2 with the `skills` 1.10.1 it requires, and `chardet` 2.2.1 from the
  lock refresh.
- Send every command's screen output and diagnostics through `cli/presentation.py`. A machine document is
  written as a two-space-indented JSON object with sorted keys and one trailing newline, so `status --json` and the
  other commands print an indented document instead of one line; human output, JSON keys, values and exit codes
  are unchanged.
- Refresh the supply at this close: pygments 2.21.1 in `uv.lock`.

### Fixed

- Run every repository Git subprocess with an isolated environment, so an inherited `GIT_DIR`, `GIT_WORK_TREE`
  or `GIT_INDEX_FILE` can no longer point a tool at another repository. The read-only parity audit, the governance
  checks and the release tools all use the one helper.
- The supply reading orders a pre-release pin below its stable release. It stopped with an error on a pin such as
  `0.2.0-beta.18` as soon as a stable release had passed the age.
- Resume a conversation whose history holds an empty `developer` message. A `developer` message of exactly one valid
  empty `input_text` block is omitted before the request is forwarded, as an empty assistant placeholder already was;
  8.0.12 refuses the whole request with `empty_portable_content`. Every other empty message stays refused, and so
  does a request that holds nothing but placeholders.

## [8.0.12] - 2026-12-21

### Added

- Continue a Codex thread after an upstream refuses its encrypted delegation. A request that carries an encrypted
  `agent_message` task keeps the envelope and ciphertext on the first attempt. When the upstream answers
  `invalid_encrypted_content` before anything is committed downstream (HTTP 400, or a stream error or
  `response.failed` before the first relayed event), the proxy makes exactly one degraded attempt: each encrypted
  agent task body is replaced by the explicit omission marker while its routing header remains, so the request never
  carries the header alone and never fabricates a task. A second refusal, a refusal after commitment, or a request
  with no encrypted agent task is relayed unchanged. The proxy still never decrypts content or edits Codex's
  transcript. The refusal is classified as `provider_bound_encrypted_content` on both the HTTP and the stream path,
  and the new `provider_bound_content_recovery_attempts` and `provider_bound_content_recovery_accepted` counters and
  log events count each attempt and each accepted degraded response.
- Runtime status (`/healthz`) reports the resolver state: threads started, thread limit, pending lookups, and
  resolved and failed lookups.

### Changed

- Remove the `"once"` retry disposition: a 400 `invalid_payload` now relays as a terminal failure like any other
  unmatched 400. Transport retries compare the stage-adjusted attempt count, and an input-variant acceptance is no
  longer recorded as compaction acceptance.
- `CONTRIBUTING.md` states the whole-repository review cadence: before every release that raises the major or minor
  version of `VERSION`, the ponytail audit and open-code-review run over the head the release is built from, and
  each finding is answered in a Change.
- Take the supply the age admits at this release's head: the reading of 2026-12-21T01:00:50Z reported no move due.
  The Changes since 8.0.11 moved `cyclopts` to 5.8.1 and `filelock` to 4.7.0, which are frozen into the native asset,
  `markdown-it-py` to 4.4.0, which Rich carries and the asset bundles, `ruff` to 0.17.8 and `ty` to 1.5.0, the
  `python:3.14.11-bookworm` release image to digest `sha256:e49d39ab…`, uv's lock `argcomplete` 3.9.3,
  `platformdirs` 4.16.0, `python-discovery` 1.9.15 and `virtualenv` 21.19.0, which come in through Nox and do not
  ship, and npm's lock `brace-expansion` 5.1.6. Held by `.config/checks/supply/policy.toml` until a toolchain Change
  admits them: uv 0.14.0, CUE 0.18.1, Renovate 45.44.0, Mise 2026.12.14, Node 26.15.1 and `jdx/mise-action` 5.6.2;
  `HengYangDS/ethos` publishes no stable release.
- The release policy's supply section names `.config/checks/supply/policy.toml` `[hold]`: a held pin records its
  admitted release and reason in the reading instead of a move, and removing its entry lets it move at the next
  refresh.

### Fixed

- Admit a payload path only when it is a canonical relative path under `bin/`. Any archive member with `.`, `..`,
  an empty segment, a backslash, a leading `/` or a Windows drive is refused by the candidate check, the archive
  inventory check, manifest validation and the serving-digest check.
- Terminate any retained listener child that is still running before the watchdog spawns a new one, so at most one
  listener child is alive at a time.
- Recognise a blank line made of `\r` alone as an SSE event boundary, in addition to `\n\n` and `\r\n\r\n`.
- Answer the handoff control endpoint with HTTP 400 to a zero or missing `Content-Length`, and with HTTP 413 only to
  a body over the control limit.
- Report one named `InstallError` at every lifecycle boundary instead of a raw operating-system, decode, type or
  subprocess failure: candidate read-back, release archive extraction, payload purge, manifest verification,
  journal checks, handoff metadata, owned-file paths, temporary-file scans, command projection and restoration,
  and the native supervision calls. `status` reports an `invalid` state for a corrupt generation selector and
  `installed_names` returns false; a failed link projection restores the prior link; signature verification hashes the trust
  anchor from the same bytes it gives `ssh-keygen`.
- Separate exit proof from liveness. An unreadable process, or a process inventory that cannot be read, raises
  `InstallError` instead of counting as exited or as no process; waiting for the serving runtime requires the
  verified listener PID and its captured executable generation; rollback verifies the running successor before
  writing a journal; every native supervision and signature subprocess call has a bounded timeout.
- Transaction recovery gates the downgrade and replay refusal on the control generation the selection names,
  treats a vanished retained predecessor as none, names both commit and rollback failure when both fail, and
  requires a strict release version and a sha256 receipt digest before writing a purge journal.
- Protocol recovery and compaction: `compact_request` keeps non-ASCII text unescaped, declines a candidate whose
  serialization raises, and reports `prompt_cache_key_removed` from the original request; empty text content has
  one definition on input and output; an empty `encrypted_content` string is refused as
  `invalid_encrypted_content`; a recovery that drops no input item is declined before the byte-length check.
- Relay: a platform whose response socket exposes no timeout raises `ReadTimeoutUnavailableError` instead of
  silently not applying the deadline; the blocked classification decodes the 400 error object and requires
  `code == "invalid_prompt"` with a `Request blocked.` message; leading zeros are stripped and port digits bounded
  before `int()`; a deadline before response headers answers with the catalog 504 failure and each truncation path
  is logged with a bounded reason; a framing rejection is counted and logged before the client write; the SSE tail
  is processed only at clean EOF and forwarded with its terminator; a generic stream read failure is named
  `read_error`, reported as `stream_read_error`; empty or relative XDG and log path overrides
  fall back to the defaults; a failed server start releases the upstream server and restores module state.
- Redaction covers scheme-prefixed credentials and quoted keys and values; the operational log is opened without
  following symbolic links and with mode 0600.
- Serving runtime: stopping a handoff child signals its process group and returns exit only when the launcher and
  the bound runtime process are both gone; a finalized retiring parent refuses a second handoff with
  `handoff_in_progress`; an unconfirmed abort is finished by a later `prepare`; a commit thread that cannot start
  aborts the prepared child, returns the session to `idle` and answers `503 handoff_prepare_failed`; an idle
  kept-alive connection times out after a bounded wait and closes quietly; the selector requires an integer
  `schema_version` and digest encode failures raise `PayloadDigestError`.
- Release and quality tooling: native builder sessions refuse a first positional argument that begins with `-`;
  the workflow YAML loader installs its own resolver mapping; quality Git fixtures run without inherited `GIT_*`
  state; the Forge guide requires the owner's agreement before rerunning a run whose jobs were all unacquired; the
  evidence policy names ignored `build/evidence/<review>-<yyyymmdd>/` as the owner of whole-repository review output.

### Removed

- `Exchange.is_responses` is removed: every exchange is a Responses exchange and the recovery paths it gated are
  unconditional.

## [8.0.11] - 2026-12-16

### Changed

- Publish from GitHub alone. The repository declares one publication peer, and everything that existed only to
  serve the second one leaves: the local `gitlab` remote, `.gitlab-ci.yml`, `.config/ci/peers/gitlab/`,
  `tools/release/publication/gitlab/`, the `gitlab` and `both` publication commands, and the GitLab entries in the
  runner, retained-step, digest, Renovate, ruff and responsibility declarations. `python -m tools.release.publication verify`
  now reads one peer through `--git-url`, `--repository` and `--anchor`, and its JSON report drops the cross-peer
  equality fields and keeps `peer_payloads_differ` for a set that holds more than one peer.
- Read the supply without a guest. The reader that reached the Parallels macOS guest through `prlctl` leaves with the
  job that ran there, so a supply reading now crosses the network only: PyPI, npm, GitHub, the Node and Python
  indexes, and the Docker Hub and GHCR registries.
- Take the supply the age admits: Mise to 2026.12.8, the release that GitHub's mise-action now installs.
- Take the supply the age admits at this release's head: the Mise that GitHub's mise-action installs to 2026.12.9,
  and the Renovate image to 45.38.0 by digest. Neither ships; of the files the native asset freezes, only `VERSION`
  changed since 8.0.10. Still held at the reading of 2026-12-16T15:17:24Z: uv 0.13.16, CUE 0.18.1, Renovate 45.39.1,
  Mise 2026.12.10, `jdx/mise-action` 5.6.2 and `HengYangDS/ethos`, which publishes no stable release.

## [8.0.10] - 2026-12-16

### Fixed

- Refuse a Responses request to a cooling upstream origin before reading its body. The refusal keeps its status
  (503 or 429), error code and `Retry-After`, and now closes the connection; previously the proxy read and sanitized
  the whole body first, so a large request spent that work and its memory on a refusal it was always going to send.
  Such a refusal no longer counts toward `responses_received`, `request_sanitized`, `large_request` or the
  sanitization record; the two cooldown-hit counters still count it. Because the origin's state is read before the
  body, a request whose framing the proxy would otherwise have refused meets the cooldown refusal while that origin
  cools.
- Count the `upstream_retry` log line's attempt from the retries the proxy has spent, subtracting only compaction
  stages: a compaction stage spends an attempt but not retry budget, so after one the first retry now reads
  `attempt=1/3` where it previously read `2/3`, and a dialogue recovery still spends budget.

### Changed

- Take the supply the age admits at this release's head: `filelock` to 4.6.1, which is frozen into the native asset,
  `pyyaml` to 6.0.5, Prettier to 3.10.3, the Renovate image to 45.35.2 by digest and `jdx/mise-action` to 5.6.1 by
  commit, with uv's lock moving `platformdirs` 4.15.1, `python-discovery` 1.9.14 and `virtualenv` 21.18.1, which come
  in through Nox and do not ship. Still held at the reading of 2026-12-16T05:58:22Z: uv 0.13.16, Renovate 45.38.0,
  Mise 2026.12.9, `jdx/mise-action` 5.6.2 and `HengYangDS/ethos`, which publishes no stable release. npm's audit
  reports the same three high findings as before the refresh, in `tar` through
  OpenSpec's `skills`, which is a development tool and does not ship.

## [8.0.9] - 2026-12-15

### Changed

- Take the supply the age admits at this release's head: `cyclopts` to 5.7.6, which is frozen into the native asset,
  the Renovate image to 45.32.4 by digest, and the `cpython-3.14.11` build to 20261211 on every declared platform,
  which changes only the interpreter the lock installs. Still held at the reading of 2026-12-15T01:03:02Z:
  `filelock` 4.6.1, `pyyaml` 6.0.5, `prettier` 3.10.3, Renovate 45.35.2, `jdx/mise-action` 5.6.1, Mise 2026.12.8
  and `HengYangDS/ethos`.
- Move `filelock` to 4.5.3, which is frozen into the native asset and brings uv's lock with it, and the Renovate
  image to 45.32.1 by digest, which only runs configuration checks. Still younger than the age at the reading of
  2026-12-14T09:14:38Z: `cyclopts` 5.7.6, `prettier` 3.10.3, `jdx/mise-action` 5.6.1 and Renovate 45.32.5.
- Move five documentation pages to the home their declared role names, and remove `docs/operations/`: the evidence
  policy to `docs/governance/`, forge operations to `docs/guides/`, and the index with the two dated records to
  `docs/research/`. The governance reader, its tests and every cross-reference read the new paths.
  `docs/evidence/supply-reading.json` stays where `release-governance` and `tools/quality/supply.py` name it.
- Move the runtime's `filelock` to 4.5.2, which is frozen into the native asset. uv's lock refreshes under its age
  and moves `python-discovery` 1.9.12 and `virtualenv` 21.17.5, which come in through Nox and do not ship.
- Refresh the declared supply. OpenSpec moves to 2.4.1, which also moves the npm lock's `skills` to 1.9.1. The
  Renovate image moves to 45.30.9 by digest. Mise moves to 2026.12.7 at the GitLab image, which GitHub installs too, and
  at `min_version`: the GitLab macOS runner's own Mise was upgraded to 2026.12.7, which lifts the hold that kept
  the image at 2026.12.5. None of these tools ships. Still younger than the age at this reading: `cyclopts` 5.7.6,
  `filelock` 4.5.3 and Renovate 45.32.3.

## [8.0.8] - 2026-12-13

### Changed

- Move ETHOS to 0.2.0-beta.15, which `ethos land --release` no longer accepts `--tag` from: the release name always
  derives from the committed `VERSION`. The operations document states the release command without the option, and
  the operations reader now refuses that form in the command's own continuation lines, so the drift cannot return.
  The agent guidance drops `sources[].sections`, and the docs registry drops `unindexed_plans` with the gate's
  `plan-discoverability` dimension; this repository reads none of them. ETHOS's own pin moves by its own rule, and
  the owner waived the release age for this pin. The landed record of the move is corrected where it said the lane
  driver still passes `--tag`: the driver was repaired the same day and its test pins that.
- Move the runtime's `cyclopts` to 5.7.5 and `filelock` to 4.5.1. The close refreshes of the Changes above took
  both; each is frozen into the native asset, so the payload differs from 8.0.7's in `VERSION` and these two
  packages.
- Refresh the declared supply. The mise `uv` moves to 0.13.15, with `required-version` in `.config/mise/uv.toml`
  and the GitLab uv image pinned to it, and the Renovate image to 45.30.4 by digest; neither tool ships, so the
  payload gains no dependency from them. Still younger than the age at this reading: filelock 4.5.3, OpenSpec
  2.4.1 and Renovate 45.32.2; mise 2026.12.7 waits because the GitLab runner runs 2026.12.5.
- Commit admission provides ETHOS's Linux prerequisites in one step owned by the CUE model and projected to both
  peers: it asks dpkg which are installed and installs only the missing ones, so an image that carries all three
  contacts no package source. GitHub's two steps and GitLab's two `before_script` lines become one command, which
  ETHOS admits as operating-system glue in `retained-steps.toml`.
- A test's elapsed bound now states liveness, compared with one bound declared for the suite and read from a clock
  the test does not patch, while a product budget is asserted through the observation the product exposes. The rule
  lives in `quality-boundaries` and in `CONTRIBUTING`'s change method, and the stalled-TLS test asserts the
  remaining budget it arms rather than spending real time.

## [8.0.7] - 2026-12-12

### Fixed

- Refuse a malformed GitLab API base, and name every missing GitLab input, before either Forge receives a release.
  `--gitlab-api-base` now refuses an address that names no host, carries credentials, a query or a fragment, or
  names an invalid port; the publisher previously reached the network and failed with an unrelated URL error.
  `both` now reads every input of both Forges before it writes to either — GitHub's trust anchors and GitLab's
  credential, token variable and trust anchor — and names each missing one; previously it published GitHub first
  and then failed on GitLab, leaving a half-published release.

### Changed

- Refresh the declared supply. The installed proxy's runtime moves to `cyclopts` 5.7.4 and `filelock` 4.5.0, with no
  interface change; its quality tooling moves to ruff 0.17.7 and ty 1.4.0, whose newer `unsound-return` check
  required one annotation in `tools/quality/supply_sources.py`. The Renovate image moves to 45.28.5, and `uv.lock`
  gains argcomplete 3.9.1, distlib 0.4.5 and virtualenv 21.17.3. The reading recorded at 2026-12-11T23:50:28Z held
  `cyclopts` 5.7.5, `filelock` 4.5.1, OpenSpec 2.4.0, Renovate 45.30.2 and mise 2026.12.6 back; ETHOS's own pin moves
  by its own rule and stays outside the refresh.

## [8.0.6] - 2026-12-11

### Changed

- Move the release runtime to Python 3.14.11 and uv to 0.13.14, and remove both supply holds. The uv 0.13.14
  `python3.14-trixie-slim` image carries 3.14.11 as its own interpreter, with the same `PYTHON_SHA256` as
  `python:3.14.11-bookworm`, so the GitLab release jobs run the admitted interpreter without a download, and
  python-build-standalone's 20261210 release publishes the `linux-aarch64` build the other hold reason named.
  `.config/checks/supply/policy.toml` now holds nothing. The owner waived uv 0.13.14's release age for this
  Change, so the reading records it as an admitted release older than its pin.
- Return the runtime to Python 3.14.10 and declare it held. The close refresh had
  moved the runtime to 3.14.11, which the GitLab release jobs cannot run: they take
  their interpreter from the pinned uv image, which ships 3.14.10, and uv 0.13.13
  has no `cpython-3.14.11` build for `linux-aarch64`. `.config/checks/supply/policy.toml`
  now declares the pins whose admitted release cannot run where the repository's jobs
  run, with the reason; the reading records a held pin and its reason instead of a move,
  and a repository check fails while a hold names no declared pin, gives no reason, or
  is missing from the reading. Remove the entry when a pinned image ships the release.
  Renovate moves 45.24.5 to 45.24.7 at digest `sha256:a9252538…382f`.
- Move the supply to the newest releases past the age: Python 3.14.10 to 3.14.11 at the development runtime
  and the release image (`python:3.14.11-bookworm`, at the index digest the tag resolves to), `filelock` 4.3.3
  to 4.4.1 with uv's lock moving platformdirs 4.14.10, python-discovery 1.9.11 and virtualenv 21.17.0
  alongside, and Renovate 45.20.7 to 45.24.5, which was 45.24.4 at the first read and 45.24.5 by the read
  before the archive. `mise run supply` now reads every declared pin from the file
  that owns it and reports what has passed the age; `mise run supply:write` records the reading in
  `docs/evidence/supply-reading.json` (48 rows, read 2026-12-10T09:51:29Z), and a repository check fails
  while that reading is missing, names another version of a declared pin, records a move it did not apply,
  or predates an active Change.
- Move the supply chain to the newest releases that the 24-hour release age
  plus Renovate's 30-minute buffer admits: the GitLab Mise image and
  `min_version` move to 2026.12.5, which GitHub's `jdx/mise-action` installs
  too, so every job that runs Mise runs it. The GitLab macOS runner, which runs
  its job outside that image with its own Homebrew Mise, reads
  `2026.12.5 macos-arm64 (2026-12-07)` (read 2026-12-08). The local
  dependency-policy tasks move to Renovate 45.19.0, and the npm lock moves
  `brace-expansion` from 5.1.2 to 5.1.4. At the supply reading of
  2026-12-08T12:11:06Z (read again before the archive), every Renovate release
  after 45.19.0, through 45.20.7, was younger than the age, as were ty 1.3.0
  and `jdx/mise-action` 5.6.0.
- Move repository governance to ETHOS 0.2.0-beta.14, written by its own
  `ethos lane repair-paradigm --pin` and locked with the release's platform
  checksums. `AGENTS.md` carries the paradigm's agent-entry paragraph in its
  opening, the one obligation beta.14 reports for this repository. beta.14's
  breaking changes do not reach it: ETHOS runs from its own Python 3.14
  runtime while this repository keeps its declared version, and the release
  tags already take the `v<VERSION>` form that `ethos land --release` now
  derives. The close refresh moves the local
  dependency-policy tasks to Renovate 45.20.1; uv's and npm's locks did not
  change. At the supply reading of 2026-12-08T17:45:47Z (read again before the
  archive), ty 1.3.0, `jdx/mise-action` 5.6.0, Python 3.14.11 and every
  Renovate release after 45.20.1, through 45.22.0, were younger than the age.
- Document in the Forge operations guide how GitHub reports a hosted job that
  no runner acquires — no step, cancelled about 15 minutes after creation, the
  annotation "The job was not acquired by Runner of type hosted even after
  multiple attempts" — and that, when every other failed job of the attempt is
  such a job, the response is `gh run rerun <run> --failed`, never a bypass of
  `Admission`; a job that a runner took is a verdict.
- Move the supply chain to the newest releases that the 24-hour release age
  plus Renovate's 30-minute buffer admits at the close of this change: the
  Python quality session's type checker moves to ty 1.3.0, GitHub's
  `jdx/mise-action` to 5.6.0 with the Mise it installs unchanged at 2026.12.5,
  the local dependency-policy tasks to Renovate 45.20.3, and the uv lock moves
  `pyinstaller-hooks-contrib`, whose build hooks PyInstaller runs, from 2026.10
  to 2026.11 for packages this product does not bundle. At the supply readings
  of 2026-12-09T00:19:29Z and 2026-12-09T01:22:07Z, every Renovate release
  after 45.20.3, through 45.23.2, was younger than the age, as was Python
  3.14.11; the npm lock did not change.
- Move the local dependency-policy tasks, `mise run dependencies:check` and
  `dependencies:inspect`, to Renovate 45.20.4, whose index digest the pin
  carries; the uv and npm locks did not change. At the supply reading of
  2026-12-09T06:17:20Z, every Renovate release after 45.20.4, through 45.24.2,
  was younger than the age, as were `filelock` 4.4.1 and Python 3.14.11.
- Move the local dependency-policy tasks, `mise run dependencies:check` and
  `dependencies:inspect`, to Renovate 45.20.5, whose index digest the pin
  carries; the uv and npm locks did not change. At the supply reading of
  2026-12-09T08:34:27Z, every Renovate release after 45.20.5, through 45.24.4,
  was younger than the age, as were `filelock` 4.4.1 and Python 3.14.11.
- Move the close refresh's three due pins. The local Node moves from 26.14.0 to
  26.15.0, and `mise lock` resolves the lock's five platform checksums for it;
  on Linux arm64 musl the artifact moves from a source build to the
  unofficial-builds prebuilt tarball the other musl platform already used.
  The local dependency-policy tasks move to Renovate 45.20.7: the
  registry's manifest of that tag answers HTTP 200 with
  `Docker-Content-Digest: sha256:890afa9d…`, the pin carries that digest, and
  `dependencies:check` and `dependencies:inspect` pass offline against the
  pulled image. The Python that `mise.lock` pins, on all five platforms, moves
  from python-build-standalone 20261026 to 20261201 at the declared 3.14.10:
  `mise lock python` writes the section, its five digests equal the release's
  `SHA256SUMS`, and the release was published 2026-12-01T17:37:37Z, past the
  release age. The close reading of 2026-12-09T15:48:32Z admits no move and
  holds `filelock` 4.4.1, Python 3.14.11 (the release image included),
  Renovate 45.25.0 and Mise 2026.12.6 as younger than the age.

### Fixed

- Date a Node release from its publisher's publication time. Renovate's
  `node-version` datasource reads a day in nodejs.org's index, so the 24-hour
  release age ran from the start of that day, and the misreading admitted Node
  26.15.0 about 17.5 hours before its line at the supply reading of
  2026-12-09T15:30:16Z. The policy now reads `nodejs/node`'s releases for that
  lookup. The pin stays: the publisher's record puts its line at
  2026-12-10T09:26:45Z.
- Keep every failed or interrupted lifecycle write bounded and recoverable.
  An atomic owned-file write that fails now raises `InstallError` naming the
  file and its OS error instead of an internal error, keeps the file's
  previous bytes and leaves no temporary file; a temporary file that a killed
  write left beside a target is removed when that target is next written or
  disposed of, and terminal cleanup removes the one that a killed write of the
  journal or of the control root's selector or installed record left behind,
  so a later install is not refused for it. A fresh installation, an upgrade
  and a reverse rollback recover
  exactly when a durable write fails once or because the disk is full: the
  payload transaction is left at the state before it, or at the finalized
  candidate, with no transaction root, journal or temporary file remaining.
  The journal is written before the transaction root and its snapshot, so a
  command killed between them no longer leaves a prepared transaction that
  recovery refuses as unowned content, and recovery closes exactly what a
  prepared transaction can own. `status` reports a journal state that no
  release writes as invalid, and `recover`, `install`, `rollback` and `reload`
  refuse it while preserving every byte.
- Run the whole `tests/quality` directory in the editing loop. `mise run quick`
  selected three hand-listed paths, so a check such as the subprocess text rule
  ran only in the full proof's matrix; a test that passed the loop and the
  release suite then failed there, and with its Change already archived the
  one-line fix cost a compensation and a second proof. The loop now names the
  directory under the marker expression that `tools/quality/python.py` owns,
  and the full inventory and the loop read that one constant. The loop runs 584
  tests instead of 167 and takes 78-108 s instead of about 40 s on this host.
- Compare a supply reading's time with a Change's creation instead of comparing dates. The creation is a
  bare local day and the reading carries an instant, so their UTC dates disagree whenever the local day has
  begun and the UTC day has not: a Change opened before 08:00 at UTC+08 demanded a reading from the future,
  and one taken at 03:26 CST failed as predating its own Change. The check now reports
  `supply_reading_predates` only when the reading is provably earlier than the creation's earliest instant,
  the start of that day at UTC+14, and reads a reading with no offset as UTC.

## [8.0.5] - 2026-12-08

### Changed

- Move the supply chain to its latest stable releases at the repository's
  24-hour release age plus Renovate's 30-minute buffer: the local
  dependency-policy tasks use Renovate 45.17.1; the uv lock moves `virtualenv`,
  which Nox uses in development, to 21.16.0; and the npm lock moves fifteen
  `@inquirer` packages, among them `@inquirer/prompts` 8.8.2 that OpenSpec
  uses, all patch releases, and `fast-wrap-ansi` from 0.2.2 to 0.2.4; and the GitLab Mise
  image and `min_version` move to 2026.12.4, which GitHub's `jdx/mise-action`
  installs too, so every job runs it. The macOS runner's own Mise, which runs
  its job outside the image, resolves 2026.12.4 through its PATH (read
  2026-12-07); an earlier attempt failed when it still ran 2026.12.3. Every
  Renovate release after 45.17.1, through 45.20.3, is younger than the age, as
  is Mise 2026.12.5, published 2026-12-07T11:23:31Z; the release's reading
  holds those two and also ty 1.3.0 and mise-action 5.6.0, and no other
  comparable pin has an admitted move. Both locks' moves had already passed the age when 8.0.4
  was prepared: that refresh read the declared pins but not the locks, so its
  entry saying that neither lock took a newer release was wrong.
- Refresh uv's and npm's locks at every change's close, not only the declared
  pins: the close runs `mise exec --locked -- uv lock --upgrade` and
  `mise exec --locked -- npm update --package-lock-only`, the environment that
  makes each read its declared release age, and reads what moved from each
  lock's own diff for removals as well as moves, because npm's `--dry-run`
  reports a lock-only update as up to date. The refresh never lowers a version
  that an earlier change admitted younger than the age, such as a security fix.
  A package that only a lock pins now moves in the same change.

### Fixed

- Say in the Forge operations guide what the publication commands read.
  `OPENAI_RESPONSES_PROXY_GITHUB_TAG_TRUST` and `RELEASE_ASSET_TRUST` carry the
  allowed-signers text, not a path, while `verify` takes its anchors as paths.
  `verify` reads none of the caller's Git configuration, so each Git URL it is
  given must fetch without a credential helper, and an SSH URL must
  authenticate through `~/.ssh/config` or the agent rather than through Git's
  own SSH settings. The guide left these to be found in the code after a
  refusal.

## [8.0.4] - 2026-12-07

### Changed

- Move the supply chain to its latest stable releases at the repository's
  24-hour and 30-minute release age: the local dependency-policy tasks use
  Renovate 45.16.0, and every Renovate release after it, through 45.17.1, is
  younger than the age. No other comparable pin has a newer admitted release,
  and neither lock took one.

### Fixed

- Read the `glab` login from whichever stream `glab` writes it on.
  `glab 1.135.0` prints its whole `auth status` report, the `Token found in …`
  line included, on standard error and leaves standard output empty, so the
  `glab` credential kind reported "no glab login" on a host whose login was
  present and working. The adapter now parses both streams, and never joins
  them into a token. The kind also refuses a token that another source
  supplies — `GITLAB_TOKEN` in the environment — rather than reading it as the
  stored login, so a host that sets one now sees that refusal where 8.0.3 read
  it as a login. 8.0.3 shipped the defect; its tag is not rewritten.
- Tell a product package by the module source below it rather than by its
  directory's name. A directory left holding only the bytecode of a previous
  run was reported as an undeclared package, and a declared package whose
  sources were gone stopped being reported as missing; both readings came from
  the same predicate.

## [8.0.3] - 2026-12-06

### Changed

- Publish to GitLab with the host's `glab` login:
  `--gitlab-credential-kind glab` reads the login `glab` holds for the host of
  `--gitlab-api-base`, in its configuration or the operating system keyring,
  and sends it as `Authorization: Bearer`. The `job-token` and `private-token`
  kinds keep their own sources and headers, and no kind falls through to
  another source.
- Bind ETHOS 0.2.0-beta.13, which governs this repository, its lanes and hosted
  commit admission on both forges. The two Python gates name their providers by
  ETHOS's catalog IDs.
- Move the supply chain to its latest stable releases at the repository's
  24-hour release age. Local checks and CI use `coverage` 7.18.0, `setup-uv`
  v10.4.2, `jdx/mise-action` v5.5.0, Node 26.14.0, ShellCheck 0.12.0, OpenSpec
  2.3.0 and Prettier 3.10.2. The uv and npm locks take the newest releases
  their ranges admit at the release age, moving `python-discovery` to 1.9.10.
- The developer tasks `quick`, `check`, `native` and `release` stop when the
  checkout's environment differs from `uv.lock`, and name `mise run fix` and
  `mise run bootstrap`.
- Refresh the supply at every change's close, at the 24-hour release age, so
  each release carries pins refreshed at the age rather than whenever someone
  last ran the updater. With the refreshes up to this release, both release
  assets bundle `cyclopts` 5.7.3 and `filelock` 4.3.3; local checks and CI use
  `ty` 1.2.0, uv 0.13.13 with its GitLab images and Mise 2026.12.3 on both
  forges; and the local dependency-policy tasks use Renovate 45.15.3.
  `min_version` becomes 2026.12.3, the Mise every runner runs, so a runner that
  falls behind stops at Mise's own version check instead of failing inside an
  attestation check. The release Python image `python:3.14.10-bookworm` was
  rebuilt by Docker Hub on 2026-12-05; the digest moves from `fbaf9120…` to
  `13a57226…`.
- A source-only change's full proof runs on its archived head, after its
  implementation tasks are ticked and the change is archived; the proof is not
  a task.

### Removed

- Python 3.12 and 3.13 support. The package requires Python `>=3.14,<3.15`;
  static analysis and coverage run on 3.14, and each forge runs its
  compatibility job once, on the platforms it covers. Release assets bundle
  Python 3.14.10, as before.

## [8.0.2] - 2026-12-03

### Changed

- Release publication writes nothing to a Forge until that Forge's tag CI has
  passed its required jobs on the release commit, so the GitLab publication
  command now takes `--commit-oid`. A publisher also refuses a bundle of
  another version than its tag before it writes anything. The new
  `python -m tools.release.publication bundle` takes the signed bundle from the
  tag's GitHub Verify run and places it in a new directory only after it
  verifies.
- Move the supply chain to its latest stable releases at the repository's
  24-hour release age. Both release assets bundle `certifi` 2026.11.20,
  `cyclopts` 5.5.3 and `filelock` 4.3.2, and the Linux asset is built in the
  rebuilt `python:3.14.10-bookworm` image. CI uses `coverage` 7.17.5, `pyyaml`
  6.0.4, `ruff` 0.17.6, `ty` 0.0.112, uv 0.13.10 with its GitLab images and
  `setup-uv` v10.4.0, and CUE 0.18.0; the local dependency-policy tasks use
  Renovate 45.3.2. The uv and npm locks take the newest releases their ranges
  admit at the release age. Under CUE 0.18.0 the CI job templates are hidden
  fields instead of definitions, and the workflows they render change only in
  these pins.

## [8.0.1] - 2026-11-28

### Changed

- Pin the ETHOS release that governs this repository, 0.2.0-beta.12, in the
  Mise configuration and lock, with its attestations verified at install.
  Hosted commit admission on both forges installs that release through Mise
  instead of building ETHOS from a source commit, and every other Mise job
  leaves it out. GitLab's Linux Mise jobs keep their installs per lock, so a
  runner downloads and verifies each locked tool once. Commit admission now
  runs the same Mise 2026.11.14 as the other jobs, which is also the oldest
  Mise the repository accepts. The release assets do not change.
- Route refusals are counted and logged under the error code that the client
  receives: `upstream_route_invalid` and `upstream_route_method_not_allowed`
  replace the counters, failure classes and log events
  `provider_route_rejected` and `provider_route_method_rejected`.
- Every Nox run stops at its first failing session: `mise run check` ends in
  seconds when governance fails, CI's `quality coverage` jobs skip coverage
  after a quality failure, and the proof's interpreter matrix stops at its first
  failing interpreter.
- Host spellings that 8.0.0 admitted are refused with HTTP 404
  `upstream_route_invalid`: a host whose last label is numeric unless it is four
  decimal octets (such as `127.1`, `0x7f.0.0.1` or `api.example.123`), and a
  name with a trailing dot (such as `api.example.com.`). Write the address in
  full, or the name without the dot.
- Pin OpenSpec 2.2.0, the latest stable release, in place of 2.0.0 as the
  repository's development tool. Governance's strict validation now fails when
  a modified requirement grows past 500 characters. The release assets do not
  change.

### Fixed

- Each upstream has one origin. The proxy writes the authority with a
  lower-case host, a decimal port without leading zeros, no port when it is
  empty or the scheme's default, and an IPv6 literal in the form of RFC 5952,
  so two spellings of one upstream share one cooldown, one set of pooled
  connections and one name in log lines. It refuses port 0, zone identifiers,
  IPvFuture, and host names with an empty label, a label longer than 63 octets
  or more than 253 octets in all, with HTTP 404 `upstream_route_invalid`.
- Idle upstream connections stay bounded however many origins clients name: at
  most 8 per address and 32 in all, and the listener closes each one about 30
  seconds after its last response, whether or not another request follows. A
  socket error while closing one cannot stop the listener.
- A data request from a client that is not local gets HTTP 403 with the JSON
  error envelope and the code `local_client_required` instead of the standard
  library's HTML page. Each refusal is counted; because any web page can cause
  one, the proxy logs at most one line a minute with the number refused, and
  the refusal never replaces the last failure in `status --json`.
- A relayed error, stream or model catalog carries the upstream's `Server` and
  `Date` once each instead of both the proxy's and the upstream's; the proxy
  adds `Date` only when the upstream sent none.
- Fields that belong to one connection are not passed on in either direction:
  every field that `Connection` names and `Trailer` are now dropped as well.
- A stream reopened before content carries the header fields of the reopened
  upstream response instead of those of the attempt that failed.
- A model catalog answered with 204 or 304 is relayed without a body or chunked
  framing, so a kept-alive client no longer reads a stray last chunk as the
  start of its next response.

## [8.0.0] - 2026-11-27

### Changed

- **Breaking:** a client's base URL names its upstream after the listener
  address, as `http://127.0.0.1:8792/<scheme>/<authority>/<base path>`; for
  `https://api.example.com/v1` it is
  `http://127.0.0.1:8792/https/api.example.com/v1`. The proxy sends
  `<base path>/responses` and `<base path>/models` to that origin with the
  client's own credential, so a new upstream needs no release. The scheme is
  `https`, or `http` for a loopback host only. The routes `/dmxapi/v1`,
  `/ucloud/v1`, `/aihubmix/v1`, `/suheai/v1` and `/upstream/v1` are gone. A
  path that names no upstream gets HTTP 404 `upstream_route_invalid` instead of
  `provider_route_not_found`, and a method that its resource does not take gets
  HTTP 404 `upstream_route_method_not_allowed` instead of
  `provider_route_method_not_allowed`. The client control plane writes the new
  base URLs.
- **Breaking:** data requests, like the handoff control request, are served
  only to a loopback client whose `Host` is a loopback address and that sends
  no `Origin` and no Fetch Metadata (`Sec-Fetch-Site`, `Sec-Fetch-Mode`, `Sec-Fetch-Dest`); a request from a web page, a top-level navigation included,
  gets HTTP 403. The handoff control request now refuses Fetch Metadata too.
- **Breaking:** the payload holds no `providers.toml`, and its manifest schema
  is 3. This release therefore refuses an installation of 7.0.2 or earlier,
  names its removal and changes nothing, and a 7.0.2 listener cannot hand off
  to it. Remove such an installation with its own
  `uninstall --purge`, then install this release; the way back is this
  release's `uninstall --purge`, then a fresh install of 7.0.2.
- Rate-limit and unavailability cooldowns are kept per upstream origin, its
  scheme, authority and base path, and log lines name `upstream=<origin>`
  instead of the provider. The performance budget `provider-route-resolution`
  is now `upstream-route-resolution`.

### Removed

- **Breaking:** `install --upstream-base-url` and the `upstream_base_url`
  runtime setting. A runtime configuration that holds the setting is refused.
- The retry of HTTP 477 `empty_response` on the DMXAPI route, its cooldown,
  the `dmx_empty_response_exhausted` error and the `wire_failure_*` counters
  of `status --json`. A 477 is relayed once, like any other client error; none
  appeared among 21,414 requests in eight days of logs read on 2026-11-27.
- Plaintext agent delivery on the UCloud route. Every upstream receives
  Codex's native collaboration messages, which UCloud delivered in a
  measurement on 2026-11-27.

## [7.0.2] - 2026-11-27

### Removed

- The DMXAPI route no longer sends the first attempt of a stateless request as
  the client wrote it; every route again builds every attempt from the projected
  request, as before 7.0.1, and `status --json` no longer reports
  `pass_through_projected_resends`. 7.0.1 brought no measured benefit: an
  alternating measurement on the day of its release gave no reasoning from
  DMXAPI on any path, its own endpoint without the proxy included. The
  measurement that 7.0.1 rested on compared request shapes at different times,
  so it did not show that the request shape decides whether DMXAPI reasons.

## [7.0.1] - 2026-11-27

### Fixed

- The DMXAPI route sends the first attempt of a stateless request
  (`store=false`, no `previous_response_id`, `conversation` or item reference)
  as the client wrote it. DMXAPI answers a changed request without reasoning
  and without an error, so Codex conversations held on DMXAPI did not reason
  through the proxy. The provider-portable grammar still admits or rejects
  every request, and every later attempt, after an HTTP 400, a transient
  failure or a stream failure before content, sends the projected request. The
  other routes are unchanged. A conversation that has switched providers
  completes on DMXAPI but does not reason there.

## [7.0.0] - 2026-11-26

### Removed

- **Breaking:** Windows is no longer supported. A release publishes the
  `macos-arm64` and `linux-x86_64` assets and no `windows-x86_64` asset, and the
  product has no Task Scheduler supervision, `.cmd` command launcher or
  `%LOCALAPPDATA%` default root; 6.0.3 is the last release with a Windows
  asset. Intel macOS, which never had an asset, is not supported either. An
  installation on macOS or Linux, and an upgrade to this release from 6.0.3 or
  earlier there, are unchanged.

### Added

- A route for Suhe.AI: `http://127.0.0.1:8792/suheai/v1` sends Responses and
  model-catalog requests to `https://suheai.cn/v1` through the same
  provider-portable projection as the other routes, with native agent-message
  delivery and no provider-specific wire policy.

### Changed

- A root override (`OPENAI_RESPONSES_PROXY_HOME` or
  `OPENAI_RESPONSES_PROXY_STATE_HOME`) that starts with `~\` is no longer read
  as the home directory, and a backslash in an override is a filename character,
  not a separator, as POSIX paths read them. Before, both were read as on
  Windows.
- GitLab verifies the supported Python versions on macOS ARM64 as well as on
  Linux, as GitHub does on macOS, and a failure there fails its pipeline. The
  product and its release assets are unchanged.
- Run the repository's own Mise jobs on Mise 2026.11.14: GitLab's from the Mise
  2026.11.14 image, GitHub's through mise-action 5.3.0, which installs that
  release. Commit admission keeps the Mise 2026.10.14 that its pinned ETHOS
  commit installs. The release assets contain no Mise.
- CI on both forges checks the documentation's links offline, as the local
  check (`mise run check`) does: links to local files and their anchors are
  checked, and no external URL is fetched, so an external host's 503 or 504 no
  longer fails a job. The repository's governance check no longer has an
  `--online-links` option. The product and its release assets are unchanged.

## [6.0.3] - 2026-11-17

### Removed

- An installed payload is read only through the generation that the selector
  names. Payload files at the installation directory's own level, which no
  release under this product's name has written, are no longer read as an
  installation: a runtime carrier, an executable, a launch agent's executable
  or a manifest there is not this product's. `uninstall --purge` of such a
  directory fails with an ownership diagnostic and preserves every byte of it;
  with no generation in the store the diagnostic is "the install directory
  holds no payload generation that this product owns; its content is
  preserved".

### Changed

- `status` of an installation directory without a selected generation reports
  `payload_integrity.detail` as "no payload generation is selected", with `ok`
  false, and a degraded state's `detail` says the same. Before, both reported
  "installed payload manifest is unavailable", or, for payload files at the
  directory's own level, a verified payload. No other field, state or exit
  status changes.
- `uninstall` reads the payload generations before it removes the native
  service, so an installation whose generation store is invalid is refused
  before anything is removed. Before, the service was removed first. On Linux
  and Windows it ends the watchdogs of every generation that the store holds.
- A first installation's command record names the executable of the
  generation that it installs. The record keeps its form, and a record that
  6.0.2 wrote during an interrupted first installation is read as before.

## [6.0.2] - 2026-11-17

### Changed

- An upgrade, a rollback or a reload whose handoff request ends without the
  listener's answer (a lost connection, a timeout or an interrupt) no longer
  restores the previous release at once. It waits for the request's timeout
  and one second, 31 seconds by default, from the moment at which the listener
  is first seen at rest, and restores then if the listener is still at rest;
  `reload` reports the failed handoff. A handoff that begins in that time is
  followed to its end.
- A listener begins a handoff only within the request's timeout of accepting
  the request's connection. It refuses a later request with HTTP 408 and
  `{"ok": false, "error": "handoff_request_expired"}`.
- The command that requests a handoff ends the request's connection with a
  reset, after an answer as well. A listener's refusal of a request that its
  controller has already given up meets that reset and is logged as
  `client_closed_mid_request`. An acknowledgement that meets it does not
  stop the handoff: the handoff goes on, and a command that still runs
  follows it to its end.
- `recover` of an interrupted upgrade or rollback whose previous release
  still serves waits 121 seconds before it restores that release, and decides
  on what the listener shows after that time. While it waits it writes one
  line to standard error, "Recovery waits 121 seconds for a handoff request
  that may still be pending."; with `--json` it writes nothing there. Its
  result on standard output does not change. An upgrade or a rollback that
  is interrupted a second time while it waits for an unanswered request
  leaves its transaction for `recover`.
- The bundled Cyclopts advances from 5.4.2 to 5.5.1. No command, option, help
  text or exit status of this product changes.

### Fixed

- A handoff request that ended without the listener's answer was rolled back
  as soon as a listener that the supervisor started showed no handoff, while
  that listener could have received the request and go on to begin and commit
  it. After a `rollback` command the older release then served while the
  selector and the installed record named the newer one, and `status` reported
  `degraded`. The controller and `recover` now restore only with evidence that
  no handoff of the request is to come: the request was never sent, the
  listener refused or acknowledged it, its handoff was seen to begin and end,
  or the time in which the listener may begin it has run out. The upgrade to
  this release is still requested by the installed 6.0.1, and a listener of
  6.0.1 or earlier does not bound that time itself.
- On Linux a handoff request of a command that had given up could reach a
  listener later, when the listener's queue of pending connections had been
  full: the listener took the connection behind connections that were made
  after it and read the request. The reset withdraws such a connection.
- `recover` restored the previous release over a listener that had handed the
  transaction off and was serving out its lease, when that listener still
  answered a health read, and it finalized a successor that its predecessor
  could still abort. It leaves both for a later `recover`.

## [6.0.1] - 2026-11-16

### Changed

- The log names how every admitted response ended: the last line of a request
  before `responses_released` names its ending, and the lines before it name
  steps, such as a retry or a recovery. A completed response that is not a
  stream wrote none; it writes `json_terminal` with the response's `status`,
  `completed` or `incomplete`. A capacity recovery whose transport fails
  writes `input_capacity_recovery_transport_error`, an exchange whose attempts
  all went to retries and recoveries writes `upstream_transport_exhausted`,
  and any other failure of the handler writes `responses_handler_exception`
  with the exception's class. `input_variant_dialogue_recovery_accepted`
  stands before the line that ends its response; it followed that line.
- A close or a reset by the client that a write of an admitted response meets
  is named once, by `downstream_client_closed` with the request's number,
  provider and path, and the proxy ends that connection. A stream wrote that
  line and then `client_closed_mid_request`; a response that was not a stream,
  an upstream error or a local failure wrote only the second, which names no
  request. An aborted connection (`ConnectionAbortedError`) counts as such a
  close; in a stream it was a `stream_handler_exception`. A client that closes
  its side in order while every write still succeeds is not seen: the response
  keeps its own ending.

### Fixed

- A client that reset a kept-alive connection between two requests was logged
  as `client_closed_mid_request`, about once for each response. Such a reset
  writes no line. The event remains for a request whose request line has been
  read and whose response is not admitted yet.
- A write of an upstream error or of a local failure that timed out was taken
  for the exchange's deadline: the proxy wrote a second answer,
  `504 upstream_deadline_exceeded`, to the same connection, and `status`
  reported that failure last. Such a response ends as
  `downstream_write_deadline`, and nothing more is written.
- A stream whose handler met a failure that it does not name
  (`stream_handler_exception`), such as a write error that is neither the
  client's close nor a timeout, left its connection open with a response body
  that had not ended. The proxy ends that connection.

## [6.0.0] - 2026-11-15

### Changed

- **Breaking:** upgrade, rollback and reload replace a running listener only by
  handoff. A runtime that does not advertise both handoff capabilities is
  refused before any change: by `install` and `rollback` with "installed
  runtime is incompatible; remove it before installing this release", and by
  `reload` with "installed runtime is not healthy enough to reload", which
  accepted one capability before. Every release from 5.0.0 on advertises both.
- A handoff that fails before its successor commits is rolled back after the
  controller reads from health that the predecessor serves as captured,
  accepts requests and has begun no handoff; it no longer sends the
  predecessor a request first.
- **Breaking:** an installation written by 5.0.6 or earlier is refused instead
  of read with defaults. A native runtime configuration without the body,
  catalog and SSE budget fields, a macOS launch agent without the Aqua and
  Background session pair, and a payload manifest without its receipt digest
  each fail with their reason and change nothing. Remove such an installation
  with the release that wrote it, then install this release.

### Fixed

- A rollback that was refused before any change left a prepared transaction
  behind, and every later command asked for `recover`. The refusal now closes
  the transaction that it opened.
- A handoff request that a listener refused without beginning the handoff was
  waited out for the whole handoff deadline and ended as an unknown outcome
  when a handoff had created that listener, which is the state of every
  listener after an upgrade, a reload or a rollback. When the listener answers
  the request with its refusal, the controller now reads that it began nothing
  and rolls back at once. A request that ends without the listener's answer is
  still waited out, because the listener may be about to begin.
- A handoff request whose timeout or lease is no finite number takes the
  default; it failed the listener's control handler. A request whose JSON
  holds a number over Python's digit limit, or on Python 3.12 and 3.13 a
  nesting past its depth limit, is refused with `400`; it ended the handler
  without an answer.
- A health response that breaks off after its headers counts as no answer; it
  failed the lifecycle command with an internal error. A handoff reply that
  breaks off is reported as unavailable handoff control; it surfaced as the
  HTTP library's own exception.

### Removed

- **Breaking:** the control routes `POST` and `DELETE /control/drain`, the
  local response `503 proxy_draining`, the `status` counters
  `responses_rejected_while_draining` and `drain_leases_expired`, its failure
  classes `draining` and `drain_lease_expired`, and the health fields
  `drain_generation` and `drain_lease_remaining_seconds`. Health keeps
  `accepting: true` and `draining: false`. A lifecycle transition never closes
  admission.
- The README section "Migrate from 4.x". The `[5.0.0]` entry records that
  migration: uninstall the earlier product with its own command, then install
  this one.

## [5.1.12] - 2026-11-14

### Changed

- Name a stream's ending in the log: `terminal=error` with the event's code,
  and, for a stream that ends without a terminal event, the type of the last
  event that the proxy accepted, as `last=`. Neither carries the event's
  message.
- Report a stream that ends with a top-level `error` event as the failure
  class `stream_error` in `status --json`. It was `stream_eof`.

### Fixed

- End a stream completely when the upstream ends it with a top-level `error`
  event. The proxy forwarded the event and then broke the connection as if the
  stream were truncated, so a provider's refusal reached the client as a
  network fault. The client now receives the event and the end of the
  response, and nothing that the upstream sends after the event. Whether a
  client then sends its request again is the client's: against a test
  upstream that ends the response completely, Codex 0.169.0 still did for an
  event whose code stands beside its type.

## [5.1.11] - 2026-11-14

### Fixed

- Reject a `--port` value that overflows a number, such as `1.0e999`, as a
  usage error with exit status 2. It ended the command with a Python traceback
  and exit status 1. The fix comes with Cyclopts 5.4.2.
- Reject a `--port` value that is not written in decimal digits as a usage
  error. A fraction, a base prefix, a digit separator, a plus sign and non-ASCII
  digits were accepted, and a fraction and a base prefix ran the command on
  another port: `8.5` as 8, `9.5` as 10 and `0x50` as 80.
- Reject a `--timeout-seconds` value above 3600, including `inf` and `1e999`,
  as a usage error. Such a value was accepted as a deadline without an upper
  bound.

### Changed

- Run the developer tools and CI jobs on Node 26.13.1, the security release
  of 2026-11-10. The release assets do not contain Node.
- Bundle `filelock` 4.2.10. Its fixes make read-write locks reject a
  non-boolean `blocking` argument, and make a contended lock raise `Timeout`
  once the elapsed time reaches the timeout; the proxy uses only a `FileLock`
  with a zero timeout. Build the Linux release assets on the current
  `python:3.14.10-bookworm` image digest.
- Bundle Cyclopts 5.4.2. The other changes since 5.3.3 concern meta apps,
  argument files, completion generation, limited-choice groups and types that
  the proxy's CLI does not use; they change no help or usage text.
- Run the developer tools and CI jobs on uv 0.13.8 with its GitLab images, the
  GitLab Mise 2026.11.8 image and mise-action 5.2.8, which retries transient
  download failures. The release assets do not contain them.
- Bundle `markdown-it-py` 4.3.0, which Rich carries. It fixes two
  quadratic-time parsing paths that crafted Markdown could stall; the proxy
  renders no Markdown.

## [5.1.10] - 2026-11-08

### Fixed

- Recover exact upstream input-length and encoded-media-budget rejections with
  one smaller historical projection when required current input permits it.
  Preserve current user and tool images, instructions and tool dependencies.
  Relay an unsafe or rejected recovery without further retry.

### Changed

- Bundle `filelock` 4.2.8 and `cyclopts` 5.3.3. Since 4.2.4, a nested acquire
  of a held lock no longer recreates a renamed parent directory, and the
  read-only reopen of a lock file keeps the path that the acquisition pinned.
  Cyclopts 5.3.3 converts a `NewType` inside a container or union to its
  underlying type and completes a default command's positional arguments
  alongside subcommands in bash, zsh and fish. Refresh the CI inputs to their
  current stable releases: mise-action 5.2.6, the GitLab Mise 2026.11.0 image,
  and uv 0.13.7 with its GitLab images. uv 0.13.7 embeds `rustls` 0.23.46,
  which fixes `GHSA-c8m5-c952-6cm4` and three low-severity `rustls` advisories.
  Mise 2026.11.0 refuses a locked install without a recorded checksum, so the
  Mise lock now records the checksums of Taplo's release assets.

## [5.1.9] - 2026-10-29

### Security

- Build the native release assets with CPython 3.14.10. Its `ssl` module now
  rejects certificate chains that contain the compromised eMudhra intermediate
  CA keys (CVE-2026-115557), and `tarfile.tar_filter()` rejects link members
  that resolve to the destination directory itself (CVE-2026-114583). The
  macOS and Windows assets use python-build-standalone 20261026, and Linux uses
  the current `python:3.14.10-bookworm` image.

### Changed

- Name the measured native payload in performance evidence. Every
  `startup-to-ready` run records the committed payload identity and the SHA-256
  of the executable that it launched, and performance verification refuses a
  run that names another payload or none.
- Bundle `cyclopts` 5.3.2 and `rich-rst` 2.2.0, and refresh the locked
  developer tools and CI inputs to their current stable releases: hatchling
  1.33.0, pyflakes 4.1.0, pytest 9.2.0, Ruff 0.17.3, ty 0.0.94, Node 26.13.0,
  uv 0.13.6 with both GitLab uv images, setup-uv 10.3.3, mise-action 5.2.4 and
  the GitLab Mise 2026.10.22 image.

## [5.1.8] - 2026-10-25

### Security

- Bundle `certifi` 2026.10.23, whose trust store no longer contains the
  `emSign Root CA - C1` and `emSign ECC Root CA - C3` roots; the bundled store
  now has 118 roots. 5.1.0 had already removed `emSign ECC Root CA - G3`.

### Changed

- Refresh the locked developer tools and CI inputs to their current stable
  releases: Ruff 0.17.2, ty 0.0.91, OpenSpec 1.15.0, mise-action 5.2.3, the
  GitLab Mise 2026.10.19 image and the current `python:3.14.9-bookworm` Linux
  release image.

### Fixed

- Bound the receipt of a handoff control request. A controller that declared a
  body and stopped sending it held its listener handler until it disconnected;
  the proxy now reads the envelope within five seconds, answers HTTP 408 and
  closes the connection without starting a handoff.

## [5.1.7] - 2026-10-25

### Changed

- An uncommitted stream that ends before any content without a
  `response.failed` event is no longer reopened. The upstream had accepted the
  request and may still be working on it, so the proxy returns
  `502 upstream_outcome_unknown` and the client decides whether to retry the
  turn. A pre-content `response.failed` is still reopened.

### Fixed

- Never send a request again after the upstream received it completely. 5.1.6
  retried every transport failure, so a connection that closed before the
  response headers sent the same request again, which can duplicate provider
  work and billing. The proxy now returns `502 upstream_outcome_unknown`;
  connection, DNS, TLS and send failures before the request was complete are
  still retried.
- Send AIHubMix requests to its documented API endpoint
  `https://api.inferera.com/v1`, the endpoint AIGW declares, instead of
  `https://aihubmix.com/v1`.
- Describe idle connection reuse accurately: an idle connection is reused only
  while it is at most 30 seconds old, and an older one is closed when it is
  next needed, not after 30 seconds.

## [5.1.6] - 2026-10-24

### Changed

- Reuse upstream connections. Sequential exchanges to one provider address keep
  one keep-alive connection, idle for at most 30 seconds, instead of opening a
  TCP connection and a TLS session for every request. A request is sent again
  only when its send fails on a reused connection, never after it was sent.

## [5.1.5] - 2026-10-24

### Fixed

- Bound every write to the client by the exchange deadline. A client that
  stopped reading held its handler, the upstream connection and an admission
  slot until it disconnected; it is now cut off at the deadline.
- Bound native DNS resolution by the exchange deadline. A stalled lookup held
  the exchange until the system resolver gave up; lookups now run on at most
  four resolver threads and the exchange stops waiting at its deadline.
- Measure `streaming-first-event` at the first event. The benchmark timed whole
  responses under that name.

## [5.1.4] - 2026-10-23

### Fixed

- Align every value of a human page in one column, two cells after its longest
  label. `reload` printed its previous and current listener PIDs one column
  apart.

## [5.1.3] - 2026-10-23

### Security

- Stop following upstream redirects. The standard redirect handling re-sent
  the client's `Authorization` header to whatever host and scheme a redirect
  named, so an upstream redirect could deliver the client's credential to
  another host. The client now receives the redirect response itself.
- Accept `/control/drain` and `/control/handoff` only from a loopback client
  whose `Host` is a loopback address and that sends no `Origin`. A web page in
  the user's browser could previously drain the listener and refuse new turns.
- Upgrade the locked developer and CI uv executors to 0.13.5, which rejects
  certificate chains containing the compromised eMudhra intermediate keys, and
  the developer Node runtime to 26.12.1, a security release.
- Upgrade the locked OpenSpec repository tool to 1.14.3, which removes `braces`
  and its GHSA-vfj7-8cjw-p6xm denial-of-service advisory from the developer npm
  tree.

### Changed

- Bundle `cyclopts` 5.3.0 and `filelock` 4.2.4, and refresh the locked
  developer tools and CI actions to their current stable releases, including
  Ruff 0.17.1, ty 0.0.90, Prettier 3.9.10 and mise-action 5.2.2.

## [5.1.2] - 2026-10-22

### Fixed

- Keep the previous listener serving its accepted responses through an
  upgrade, reload or rollback until they end or reach the configured upstream
  timeout, at most 900 seconds, instead of ending them when the lifecycle
  timeout, 30 seconds by default, expires. The command returns after that
  listener exits.

## [5.1.1] - 2026-10-22

### Security

- Build the native release assets with CPython 3.14.9. The macOS and Windows
  assets bundle OpenSSL 3.5.9 instead of 3.5.7, and the Linux asset builds on
  the current `python:3.14.9-bookworm` image. This brings in the OpenSSL 3.5.8
  and 3.5.9 and CPython 3.14.8 and 3.14.9 security fixes.
- Upgrade the locked developer virtualenv to 21.14.12, which fixes the
  activation-script and console-launcher advisories published on 2026-10-21,
  such as GHSA-5vjq-rrrf-7h2q.

## [5.1.0] - 2026-10-22

### Security

- Upgrade the packaged Mozilla CA trust store to `certifi` 2026.10.19. Outbound
  TLS no longer trusts emSign ECC Root CA - G3, whose compromised intermediate
  keys GHSA-6q48-6c7w-9gw2 covers; the unaffected emSign roots remain.
- Upgrade the locked developer and CI uv executors to 0.13.4, removing the
  compromised emSign CA trust covered by GHSA-hq85-5cpj-mr62.

### Added

- Every successful `--json` result carries `next`: the one safe follow-up
  command that the human output names, or `null` when nothing follows. Human
  and JSON output now derive it from the same result.

### Changed

- Write watchdog and listener lifecycle log lines as `event=` fields, as
  request events already are, instead of free-form messages such as
  `ERROR failed to spawn proxy`. Update log searches that match the earlier
  messages.
- Read only payload transaction journals in the current format; an earlier
  journal is reported as unsupported. Finish a transaction that 5.0.x
  interrupted with that release's `recover` before upgrading.

### Fixed

- Admit a Responses request body only with one ASCII decimal `Content-Length`,
  at most 64 MiB, received within 30 seconds. Transfer encodings, missing,
  repeated or invalid lengths and truncated bodies receive HTTP 400
  `request_framing_rejected`; oversized bodies receive HTTP 413 and late bodies
  HTTP 408, both `request_body_rejected`. Rejections send nothing upstream and
  close the connection. A fresh installation can set
  `OPENAI_RESPONSES_PROXY_REQUEST_BODY_MAX_BYTES` and
  `OPENAI_RESPONSES_PROXY_REQUEST_BODY_TIMEOUT`; upgrades keep persisted values.
- Reject request JSON containing `NaN`, `Infinity`, `-Infinity`, a number too
  large to represent or nesting beyond the parser's limit with HTTP 400
  `provider_portable_projection_rejected` and reason `invalid_json` before any
  upstream request, instead of forwarding non-finite numbers or dropping the
  connection. Relay an upstream error body nested too deeply to classify once,
  unchanged.
- Reject a non-string replay `role` or `phase`, or local shell call `status`,
  with HTTP 400 `provider_portable_projection_rejected` and a fixed reason
  instead of dropping the connection. Plaintext agent delivery checks call types
  and names only inside its selected namespace; unrelated items keep their
  bytes.
- Spend the configured upstream timeout as one deadline per Responses exchange
  instead of a fresh timeout for each attempt's headers. Connection setup,
  request writes, headers, retry waits, error and JSON body reads and SSE
  reconnects draw on it; trickled framing cannot extend it. Expiry before output
  returns 504 `upstream_deadline_exceeded` without another request, and a
  committed stream closes without a successful terminator. Upstream error
  bodies over 8 MiB or unreadable return 502 `upstream_error_body_unreadable`.
  System DNS resolution cannot be interrupted.
- Count every started SSE reconnect, including one whose headers fail, in the
  `attempts` field of the 503 `stream_pre_content_exhausted` error.
- Bound model-catalog requests by their own 30-second deadline and 8 MiB body
  limit, covering headers, body reads, downstream writes and relayed HTTP
  errors; expired headers return HTTP 504 `catalog_deadline_exceeded`.
  Truncated, oversized or failed bodies close the connection after the relayed
  prefix; a truncated body no longer ends as complete. A fresh installation can
  set `OPENAI_RESPONSES_PROXY_CATALOG_TIMEOUT` and
  `OPENAI_RESPONSES_PROXY_CATALOG_MAX_BYTES`.
- Verify rollback snapshot bytes against their original journal digest before
  activation or restoration. Replaced snapshots and symbolic links now refuse
  before changing command projections, generations, or native services.
- Delete only journal-recorded files, as `uninstall --purge` already does, when
  rollback discards a candidate generation, finalization retires an older one
  or a finished transaction removes its rollback snapshot, instead of deleting
  directories recursively. Replaced files, symbolic links and unlisted content
  stay; `status` reports `recovery_required` and `recover` retries the cleanup.
- Bound SSE events and held pre-content data without limiting total stream
  output; over-limit streams fail without replay or fabricated completion.
- Extend fragmented SSE data in place and scan only the new framing suffix,
  instead of repeatedly copying and scanning the entire pending event.
- Validate compaction's actual retained input, including pinned earlier calls,
  instead of rejecting a legal candidate through a suffix-only precheck.
- Preserve custom-tool message input through selected plaintext delegation,
  instead of reading function-only arguments or adding function-only metadata.
- Validate Provider-local search relationships before removing their replay
  items, so orphaned or duplicate history cannot bypass the shared boundary.
- Classify standalone cross-task results consistently in replay, diagnostics
  and recovery instead of reporting a missing tool call. Reject repeated output
  identities and custom-tool outputs that claim the function-delivery shape.
- Preserve the latest system and developer instructions during bounded
  execution-failure recovery, alongside the current task, native turn controls
  and tool dependencies. Validation and execution recovery now share one
  current-turn selection instead of silently dropping instruction roles.
- Keep native delegation messages and retained messages' original content,
  such as images, in the invalid `input` union fallback, refusing it when they
  exceed its budget, instead of reducing messages to text. `response_failed`
  recovery now also applies to requests carrying native delegation.
- Build each later recovery stage from the request the failed attempt sent, so
  a compacted `response_failed` retry is not followed by a fallback that is no
  smaller; the client receives the upstream error or 503
  `response_failed_recovery_exhausted`.
- Keep the default Windows state root, which holds the lifecycle lock and logs,
  outside the installation root as `%LOCALAPPDATA%\openai-responses-proxy-state`.
  A fresh default installation no longer refuses its own lock directory as
  unverified content, and purge no longer reports it as leftover content.
- Make `doctor` name `install --help` only when installing the installed
  artifact restores a verified payload's missing supervision or command. An
  unverified payload, a foreign command, an unverified listener, or a missing
  command beside running supervision now leads to `status --json` rather than to
  an install that refuses. The `recover` and `uninstall --purge` help now states
  exactly what each resolves or removes.

## [5.0.6] - 2026-10-13

### Fixed

- Reject terminal message-tool calls with missing or unreadable arguments even
  when their status remains `in_progress`, while preserving valid initial
  streaming events and already committed output.
- Recognize public Git signature fingerprints without weakening secret detection.

## [5.0.5] - 2026-10-13

### Fixed

- Restore native supervision by installing the installed artifact. `uninstall`
  preserves the verified payload, but the same signed artifact was then refused
  as "not the verified active installation" while `doctor` named
  `install --help`, so only `uninstall --purge` and a fresh installation
  restored service. `install` now restores the command and native supervision of
  that artifact's verified installation when supervision is absent or declared
  but not running, without replacing payload files, and returns `installed`
  after the serving listener is proved. `doctor` names `install --help` whenever
  native supervision is absent.
- Refuse a rollback that nothing serves before any change. With no runtime on
  the installed port, `rollback --to-release <predecessor>` activated and started
  the predecessor and then failed with "rollback requires a verified running
  successor". It now refuses first and changes nothing; start a `stopped`
  installation with `reload` before rolling back.

## [5.0.4] - 2026-10-12

### Fixed

- Give a stopped installation one supported restart path. When a verified
  installation keeps its owned supervisor declaration but neither the
  supervisor nor a listener runs, for example after a restart, `status` and
  `doctor` report `stopped` and name `reload`, which binds the native supervisor
  and proves the serving listener before returning `started`. `doctor` no
  longer recommends a reload that cannot act on a runtime-less installation.
- Restore native supervision through `reload` while the listener still serves.
  After an operator bootout or a lost supervisor registration, `doctor` named
  `reload`, whose same-payload handoff left the watchdog stopped, so diagnosis
  repeated. `reload` now rebinds the native supervisor to the lifecycle control
  executable after every proven handoff, as an upgrade does, and refuses before
  any change when the owned declaration does not bind that executable. `doctor`
  names `status --json` instead when supervision is absent or unknown.
- Report a native supervisor definition that another release rendered. An
  upgrade run by an older installed command binds supervision with that
  command's adapter, so a 5.0.1 or 5.0.2 command installing 5.0.3 kept the
  Background-only launch agent while `status` reported `running`. `status` now
  reports the service as `outdated` when the owned launch agent or systemd unit
  differs from the installed release's rendering, or a Windows task's action
  does, and `doctor` names `reload`, which renders the current definition. A
  running supervisor whose definition does not name the lifecycle control
  executable is reported as degraded.

## [5.0.3] - 2026-10-12

### Fixed

- Restore the macOS watchdog after a restart. Its launch agent now admits the
  Aqua session, and installation with a GUI login registers it in that login's
  domain, which launchd reloads at every GUI login. A Background-only
  user-domain registration from 5.0.1 or 5.0.2 is migrated; without a GUI login
  the watchdog keeps the user-domain Background session.
- Recheck the exact owned payload during a bounded Windows delete-sharing
  retry. Replacement files stay protected, permissions stay unchanged, and a
  persistent native error keeps recovery authority.
- Stop and verify an interrupted first installation's native service and
  processes before recovery discards its payload or journal. A missing health
  response no longer permits a successful rollback with a service left behind,
  and uncertain cleanup preserves recovery authority.
- Verify selector, rollback snapshot, and command ownership before stopping a
  recovery candidate, and treat only the exact native not-found results of a
  Windows task query as an absent task.
- Report the failing phase of an unproved native process exit instead of a
  bare failure, and keep the surviving generations' teardown running.
- Preserve the initial installation failure when native cleanup or payload
  rollback also fails, and report numeric generation-removal errors without
  exposing private paths.
- Reject reload results without distinct positive process IDs and cleanup
  results with invalid process counts instead of reporting false success.
- Reject a dated `Unreleased` changelog heading instead of accepting
  manufactured release history.
- Bound the local commit-subject range at the fork point when the integration
  base has moved past a lane, so a lane behind its moved base reports its own
  subjects instead of the whole reachable history.

### Changed

- Require statement and measured branch coverage strictly above 95 percent for
  every source root, so a root measured exactly at the floor no longer passes
  and the admission command reports that ratio as not above the floor.

## [5.0.2] - 2026-10-11

### Fixed

- Identify live SSE format and selected collaboration validation failures by
  fixed protocol reason codes without logging private arguments or replaying
  committed output.

## [5.0.1] - 2026-10-10

### Fixed

- Run the macOS watchdog in the user's launchd Background domain, migrating an
  owned legacy GUI registration only after exact process exit and service removal.
- Preserve launch-agent carrier ownership and preimages during installation
  and removal, and observe registered services even when their carrier is missing.
- Treat a macOS process whose argv psutil cannot read (an errno-0
  `sysctl(KERN_PROCARGS2)` denial raised as `SystemError`) as inaccessible, so
  one exiting host process no longer aborts lifecycle process discovery.

### Changed

- Describe qualified readable collaboration, streaming, replay, bounded recovery
  and native lifecycle consistently in the product overview and package metadata.

## [5.0.0] - 2026-10-10

### Changed

- Rename the product, Python package, command, environment namespace, native
  service, repository family, and release assets to OpenAI Responses Proxy.
  Existing installations migrate through explicit native uninstall and fresh
  installation; published predecessor assets retain their original identities.
- Keep account selection, credentials, client configuration, and model selection
  with their existing client control planes.

### Added

- Select one ordinary Responses upstream during native installation with
  `--upstream-base-url`; the isolated `/upstream/v1` route retains its selection
  across reload and recovery without altering the released provider routes.
- Qualify ordinary Responses clients independently of Codex through actual
  tool calls, replay, streaming, errors, and native lifecycle acceptance.

## [4.0.6] - 2026-10-08

### Fixed

- Select readable native agent delegation before generation on the UCloud
  route, restoring exact message arguments and native delivery metadata for
  JSON and streaming responses. Preserve earlier encrypted history and refuse
  unproved plaintext output.
- Preserve native encrypted-argument replay metadata and explicitly empty
  current-turn tool catalogs, allowing native resume and compaction to retain
  complete agent messages.

## [4.0.5] - 2026-09-23

### Changed

- Bind `VERSION`, local product tags, and this Changelog as one release
  identity; enforce Keep a Changelog structure and fold unpublished historical
  headings into the releases that actually carried their changes.

### Fixed

- Preserve current-turn tool catalogs and compaction controls during Responses
  projection and recovery, restoring Codex tool invocation through the Proxy.
- Preserve encrypted delegated task bodies when an upstream rejects ciphertext;
  do not retry with a header-only task.
- Reject incomplete lifecycle results instead of presenting false success, and
  keep native failure diagnostics free of private host details.

## [4.0.4] - 2026-09-19

### Changed

- Refresh the locked Python, Node, uv, OpenSpec, formatting, linting, packaging,
  CI action, and container-image dependency graph to the latest compatible
  stable releases verified by the repository supply-chain checks.
- Bind product, quality, configuration, and release responsibilities to their
  canonical semantic owners, removing duplicated repository policy carriers.

### Fixed

- Observe the terminal process state after bounded lifecycle waits, preventing
  a completed child from being reported as still running.
- Verify published native release assets on macOS, Linux, and Windows through
  the shared release lifecycle contract.

## [4.0.3] - 2026-09-18

### Fixed

- Retire the watchdog and prewarm processes owned by an obsolete payload
  generation before deleting its files. Windows purge and upgrade no longer
  fail when those processes retain native modules from the retired generation.
- Bind commit admission to the exact Forge event object and keep the commit
  policy in its declared ETHOS profile instead of a duplicate repository file.

## [4.0.2] - 2026-09-16

### Fixed

- Preserve named asynchronous tool deliveries after an initial result. Keep
  each later result in its original position with explicit tool attribution,
  rather than rejecting valid continuing conversations as duplicate output.
- Share delivery admission across replay projection, diagnostics and bounded
  recovery while retaining rejection of repeated identities and mismatched calls.
- Preserve encrypted agent-task bodies and native envelopes instead of sending
  only their visible routing headers. Reject malformed ciphertext and prevent
  shrinking recovery from dropping required agent-control input.

## [4.0.1] - 2026-09-15

### Fixed

- Forward available SSE events without waiting for an application buffer to
  fill. Finish each HTTP response at its terminal event even when the upstream
  leaves its connection open.
- Release upstream connections when downstream writes fail. Preserve an
  interrupted committed stream as truncated HTTP instead of appending another
  status line or a successful chunk terminator; never replay delivered output.
- Isolate concurrent CI dependency-cache writers and refresh stable repository
  tooling dependencies without changing the supported Python range.

## [4.0.0] - 2026-09-15

### Changed

- Require durable generation-based installations for in-place upgrades.
  Older flat installations must be explicitly uninstalled before a fresh
  install; their removed migration path is the breaking change in this release.
- Keep installation, rollback, recovery and purge on one transaction owner;
  retain interrupted cleanup authority until exact owned resources are retired.
- Require a reachable Linux user service manager without changing the host's
  lingering policy or leaving a fallback service behind.

### Fixed

- Recover output-free upstream `server_error` streams within the existing
  reconnect deadline. SSE comments, heartbeats, `[DONE]` and JSON whitespace
  no longer prematurely commit a retry-safe response. Already-delivered output,
  tool calls, permanent failures and unknown failures are never replayed.
- Report bounded stream failure classes and request identifiers without logging
  upstream messages or caller payloads.
- Preserve exact active installations and restore prior generation projections
  through interrupted lifecycle transitions.
- Validate publication, native asset and quality-policy identities strictly;
  verify product, tooling and orchestration coverage independently.

## [3.1.17] - 2026-09-12

### Fixed

- Preserve inline PNG, JPEG, WebP, and GIF image data URLs through Responses
  replay and classified retries without changing image bytes, detail, or order.
  Image-only dialogue and paired tool results remain available to the model.

## [3.1.16] - 2026-09-05

### Fixed

- Preserve request admission during capability-qualified upgrade and rollback
  handoff, so new and in-flight Responses requests are not rejected with
  `proxy_draining`; retain bounded draining only for legacy native-generation
  replacement.

## [3.1.15] - 2026-09-04

### Fixed

- Omit the exact non-semantic empty assistant placeholder emitted by Codex
  during replay while preserving subsequent portable history and continuing to
  reject every other empty or unproved dialogue shape.

## [3.1.14] - 2026-09-02

### Fixed

- Bind rollback to an explicit target release, return an idempotent no-op when
  that release is already proven active, and reject unrelated targets before
  lifecycle mutation.
- Close an interrupted, unselected reverse transaction after proving the
  selected installation, command, immutable payload, and accepting runtime are
  unchanged, without requiring a restoration snapshot that was never needed.

## [3.1.13] - 2026-09-02

### Fixed

- Reject malformed, unsupported, or incomplete Codex local-shell replay before
  upstream dispatch while removing valid complete call/output pairs without
  disturbing the current dialogue.

## [3.1.12] - 2026-09-01

### Changed

- Use one Ruff configuration for source and docstring policy instead of a
  parallel docstring-only configuration.

### Fixed

- Classify Responses input items through one authority so valid Codex-local
  shell call/output history is removed as a complete pair while current
  dialogue continues, and report recognized unsupported items as schema drift
  rather than unknown input.

## [3.1.11] - 2026-08-31

### Fixed

- Make GitLab publication retries reuse byte-identical generic-package assets
  instead of creating duplicate file records, and retain bounded provider
  response details when the API rejects a request.

## [3.1.10] - 2026-08-31

### Fixed

- Preserve the caller's active branch, HEAD, index, and worktree while
  verifying an annotated release tag against its expected commit.

## [3.1.9] - 2026-08-31

### Fixed

- Accept Codex 0.151.0 function-call outputs carrying documented namespace
  metadata, while keeping that metadata outside the provider-portable outbound
  pair and continuing to reject unproved output fields.

## [3.1.8] - 2026-08-31

### Fixed

- Replay bounded standalone cross-task tool deliveries as deterministic
  provider-neutral assistant messages without inventing call identities or
  modifying conversation history.

## [3.1.7] - 2026-08-30

### Changed

- Remove obsolete root and archived-change Commitment carriers now that
  official OpenSpec artifacts are the sole repository intent source.

### Fixed

- Isolate native handoff diagnostics so lifecycle tests cannot leak logs into
  the repository or another test's state.
- Correct macOS launchd override guidance without introducing unsafe
  domain-wide cleanup behavior.

## [3.1.6] - 2026-08-29

### Changed

- Refresh the locked Python and Node development toolchains to their current
  stable releases while preserving deterministic, attested installation.
- Define one strict branch-role policy for work, proposal, candidate,
  accepted, and release refs across local, GitLab, and GitHub workflows.

## [3.1.5] - 2026-08-29

### Changed

- Remove unconsumed OpenSpec summary, scope, capability, and index carriers so
  the official OpenSpec artifacts remain the sole repository intent model.

### Fixed

- Make published-predecessor downloads shell-independent so the same release
  compatibility path runs on macOS, Linux, and Windows.

## [3.1.4] - 2026-08-28

### Fixed

- Make `uninstall --purge` preserve and report unverified control-root residue
  instead of claiming complete removal, and reject a later installation before
  it can create an invalid predecessor-free transaction.

## [3.1.3] - 2026-08-28

### Fixed

- Keep the installed lifecycle command on the newest verified selected release
  when the serving payload rolls back, so PATH-based status, diagnosis,
  recovery, reversal, uninstall, and future upgrade admission remain current.

## [3.1.2] - 2026-08-26

### Fixed

- Complete native handoff by proving the exact predecessor process generation
  has exited and the finalized successor generation remains healthy, rather
  than waiting for platform-specific TCP-owner attribution to move.
- Use the same portable completion proof for reload, upgrade, rollback, and
  controller-failure resolution.

## [3.1.1] - 2026-08-26

### Fixed

- Require rollback to prove that the finalized predecessor PID is the sole
  verified product listener before reporting success, eliminating the
  transient false-success interval while the displaced generation drains.

## [3.1.0] - 2026-08-25

### Added

- Add explicit one-step rollback to the sole verified predecessor retained by
  the last successful upgrade, using the existing transaction, native-service,
  handoff, and runtime-identity owners.

### Changed

- Make retained-generation promotion one idempotent finalization transition:
  verify, materialize, atomically select, clean superseded generations, and
  resume safely after interruption at either filesystem boundary.
- Keep rollback and recovery semantically distinct, and project retained state
  as transaction-owned while an installation transaction is active.

## [3.0.5] - 2026-08-25

### Fixed

- Distinguish missing, malformed, and incomplete payload transaction journals,
  so `recover` reports the exact unavailable recovery authority instead of one
  ambiguous failure.
- Preserve rollback and recovery authority across native lifecycle transitions.
- Make native lifecycle teardown own the exact temporary service, process set,
  and macOS launch-agent path, preventing test services from leaking into the
  host while preserving the installed service.

## [3.0.4] - 2026-08-24

### Fixed

- Preserve each GitLab publication credential kind exactly, using the matching
  environment variable and HTTP header without guessing or fallback.
- Compose validated GitHub and GitLab job evidence through one provider-neutral
  publication schema so byte-identical releases can be proved without parallel
  evaluator shapes.
- Prove native macOS lifecycle tests leave no new product-owned launchd
  registration, override, process, or plist residue while preserving the
  installed service.

## [3.0.3] - 2026-08-24

### Fixed

- Remove empty directory residue nested below files retired from the verified
  predecessor payload while preserving every unowned file and symlink.

## [3.0.2] - 2026-08-23

### Fixed

- Prove the installed native service lifecycle on macOS, Linux, and Windows,
  including exact teardown after interrupted validation without touching the
  canonical service.
- Build Linux release bytes in the pinned container and validate the resulting
  executable against a real user systemd manager on a native Linux runner.
- Derive the supported release-platform inventory from one product identity
  authority and remove the redundant runtime dependency used only for home
  directory discovery.

## [3.0.1] - 2026-08-23

### Fixed

- Decouple native payload prewarm from public CLI syntax through one private,
  version-neutral executable role, preventing future command cleanup from
  breaking transactional upgrades.
- Document the one-time verified-successor bootstrap required when upgrading
  directly from a 2.x installer that predates the stable private protocol.

## [3.0.0] - 2026-08-23

### Changed

- Expose release identity through the conventional top-level `--version`
  option and remove the redundant `version` subcommand.

## [2.0.58] - 2026-08-22

### Fixed

- Keep the native runtime carrier stable across supported installer generations,
  so the published predecessor can start and hand off to its signed successor
  without a schema migration layer.
- Keep exact macOS launch-agent ownership in the live installation context
  rather than persisting a host-only home path in the product runtime carrier.
- Resume supported upgrades from `2.0.56`; `2.0.57` is an unusable intermediate
  release and is not an upgrade predecessor.

## [2.0.57] - 2026-08-22

### Changed

- Generate the GitHub and GitLab verification graphs from one CUE definition,
  with separately observable source, quality, Python 3.12–3.14, performance,
  native-platform, promotion, and release responsibilities.
- Strengthen the repository quality contract for formatting, types, docstrings,
  dependencies, dead code, naming, documentation, links, secrets, architecture,
  coverage, and repository hygiene without warning suppressions.
- Add measured latency, throughput, startup, handoff, status, streaming, and
  large-payload memory budgets using the locked `pyperf` toolchain.
- Build one provider-neutral signed release bundle for independent byte-exact
  publication and verification by GitHub and GitLab.
- Provision the repository-owned projection toolchain in release-tag governance
  so a clean hosted runner can verify the generated Forge workflows.
- Require current upgrades to begin from the canonical installed executable;
  remove the consumed alternate-launcher migration bridge and its parallel
  handoff authority.

### Fixed

- Bind macOS test services to their exact launchd target and teardown owner so
  native lifecycle tests cannot leave temporary background services or touch
  the installed production listener.

## [2.0.56] - 2026-08-21

### Changed

- Require every private service role to read the executable-owned
  `runtime-config.json`; the temporary `2.0.52 → 2.0.55` carrier bridge has
  completed its migration and is no longer part of the product.
- Define native forward-upgrade support through the immediately preceding
  released runtime instead of retaining historical fallback behavior.

## [2.0.55] - 2026-08-21

### Fixed

- Let the successor handoff child materialize the sole `runtime-config.json`
  carrier when an admitted published predecessor predates that carrier, while
  rejecting partial predecessor settings and keeping every other private role
  fail-closed.
- Drive published-predecessor compatibility with the predecessor executable
  that users actually invoke, preventing candidate-driven false-positive
  upgrade proof.

## [2.0.54] - 2026-08-21

### Fixed

- Keep exact-successor health observation bounded across failed reads during
  native listener handoff, so a proven successor is not rolled back while
  ownership is transferring.

## [2.0.53] - 2026-08-20

### Fixed

- Move native-supervisor rebinding from the handoff child into the installer
  transaction before listener transfer, so Linux and Windows successors do not
  terminate or replace the process that is actively finalizing the handoff.
- Replace the macOS watchdog by exact launchd service generation, proving the
  predecessor process exited and the successor executes the committed payload
  without interrupting the independent listener.
- Make `runtime-config.json` the sole secret-free runtime carrier used by the
  product, watchdog, and native-service projections; remove duplicated
  platform configuration state.
- Bind native service inspection and teardown to the exact executable, service
  label, and platform registration target so isolated lifecycle tests cannot
  leak persistent host services or touch the canonical installation.
- Project the same supervision contract through launchd, systemd user services,
  and Windows Task Scheduler while retaining native platform registration and
  diagnostics.

## [2.0.52] - 2026-08-20

### Fixed

- Restart native supervision from the committed release before listener
  handoff, restore predecessor supervision after rollback, and reap
  watchdog-owned listener children so upgrades leave no stale supervisor
  generation or zombie process.

## [2.0.51] - 2026-08-20

### Fixed

- Retire files owned only by the verified predecessor payload while preserving
  unknown installation content and restoring the complete prior projection on
  rollback.
- Finalize an upgrade only after the shared listener reports the exact
  successor process and payload identity; record a concise, secret-safe failure
  phase when convergence fails.
- Isolate frozen-executable prewarm from inherited Python runtime variables.
- Exercise a real signed predecessor release through fresh installation,
  concurrent request and SSE handoff, reload, purge, and transaction cleanup.

## [2.0.50] - 2026-08-19

### Fixed

- Recover canonical empty prepared installation transactions while preserving
  ambiguous or mutated residue for explicit diagnosis.
- Reconcile an install-owned alternate launcher into the canonical native
  executable through a retry-safe protocol-v2 handoff without interrupting an
  active response.
- Bind alternate native services to their selected payload and state roots,
  and verify a handoff child by its canonical kernel executable when the
  process argument still names the retiring bridge.
- Read handoff release identity from the verified payload manifest instead of
  a stale installation-root version file.
- Make every public command's help, parameter validation, human output, JSON
  output, next action, and exit status explicit and consistent in the native
  product interface.
- Preserve the Windows system root in the otherwise isolated native command
  test environment, so the packaged executable can load side-by-side system
  assemblies while still proving that it does not require Python on `PATH`.
- Keep human CLI output encodable by the default Windows console code page
  while retaining the same aligned, scannable result model.

## [2.0.47] - 2026-08-19

### Fixed

- Align GitLab tag verification with the provider-neutral three-argument CLI
  contract, removing the retired Forge positional token that blocked the
  `v2.0.46` tag pipeline.

## [2.0.46] - 2026-08-19

### Fixed

- Validate ordinary and published source checkouts with release-state-aware
  metadata tests instead of invoking the pre-tag preparation contract after a
  release tag already exists.

## [2.0.45] - 2026-08-19

### Fixed

- Pin every native release asset to Python 3.14.7 and reject platform-specific
  interpreter drift before packaging.
- Build outbound TLS contexts from the packaged Mozilla CA trust store instead
  of relying on host-dependent certificate discovery.
- Preserve secret-safe transport diagnostics for exception class, errno, and
  TLS verification code without recording upstream messages or request data.
- Derive native supervision identity from alternate installation roots so
  isolated validation cannot unload or replace the canonical service.

## [2.0.44] - 2026-08-18

### Changed

- Refresh the locked runtime and release toolchain to current stable versions.
- Keep provider-native GitLab and GitHub publication independent.

## [2.0.43] - 2026-08-17

### Changed

- Refresh the complete locked Python dependency graph to current stable
  releases.
- Use `origin` as the sole GitLab remote authority and remove the redundant
  release-only alias.

## [2.0.42] - 2026-08-17

### Changed

- Remove the obsolete Claims, Chronicle, and repository `evidence/` authority;
  current product source, specifications, tests, and Forge-native records now
  retain their own evidence without a parallel taxonomy.
- Align documentation and decision-record names with their semantic owners,
  removing ambiguous directory indexes and redundant repository checks.

## [2.0.41] - 2026-08-17

### Fixed

- Bind each Forge audit to the projection receipt for its exact provider tip,
  so provenance continuity is explicit and stale or drifting coordinates fail
  closed.
- Derive audited branch roles from repository policy and fetch release tags in
  one bounded operation, removing false residue reports and avoidable latency.

## [2.0.40] - 2026-08-16

### Changed

- Replace heuristic quality checks with positive, risk-backed repository
  contracts.
- Clarify provider admission, authority boundaries, and repository information
  architecture.
- Update the locked development toolchain.

## [2.0.39] - 2026-08-16

### Fixed

- Make independent Linux native builds byte-identical by collecting `ctypes`
  through PyInstaller's supported source-module mode.
- Prewarm the exact committed successor executable and honor the configured
  installation deadline during transactional handoff.

## [2.0.38] - 2026-08-15

### Fixed

- Verify the native user-command projection by exact file identity on Windows,
  where the product uses a hard link, while retaining exact symbolic-link
  assertions on macOS and Linux.
- Build lifecycle status fixtures from host-native absolute paths so the
  Windows matrix tests installed-state validation instead of POSIX syntax.

## [2.0.37] - 2026-08-15

### Added

- Project the verified native executable into the current user's platform
  command directory as part of the payload transaction, without wrappers or
  shell-profile changes.
- Report command discoverability in `status` and `doctor` from the same
  installed-state authority used by upgrade and uninstall.

### Fixed

- Read the installed release from canonical installed state instead of a
  nonexistent `VERSION` file inside the installed payload.
- Roll back and uninstall only the exact command link owned by the installed
  payload, including when the invoking shell's environment has changed.

## [2.0.36] - 2026-08-15

### Fixed

- Install the locked project runtime together with the quality tool group in
  GitLab publication jobs, so repository release commands can import their
  declared Cyclopts dependency.
- Preserve GitLab and GitHub as independent publication planes; the forward
  patch does not change proxy runtime behavior or provider configuration.

## [2.0.35] - 2026-08-15

### Fixed

- Publish GitLab releases from the immutable repository runtime without mutable
  operating-system package installation.
- Preserve the failed GitLab 2.0.34 release while GitLab and GitHub publish the
  forward patch independently.

## [2.0.34] - 2026-08-14

### Fixed

- Keep every GitLab post-sync command on the Python environment selected by
  uv, and cache UV-managed compatibility runtimes by target platform.

## [2.0.33] - 2026-08-14

### Fixed

- Restore failed native upgrades exactly by removing bundle members introduced
  only by the rejected candidate.

## [2.0.32] - 2026-08-14

### Fixed

- Verify the selected native archive and platform manifest as members of the
  complete signed multi-platform checksum manifest. Formal releases no longer
  fail installation merely because the manifest also contains other platforms.

## [2.0.31] - 2026-08-11

### Fixed

- Remove installer-local metadata before native executable freezing so common
  platform assets built independently by GitLab and GitHub are byte-identical.

## [2.0.30] - 2026-08-11

### Fixed

- Write the GitHub Linux asset through the container's runtime workspace path
  while the host-side upload action reads the equivalent workspace expression.

## [2.0.29] - 2026-08-11

### Fixed

- Publish the Linux native asset from a workspace path shared by the GitHub
  job container and host-side artifact uploader.
- Treat an exact-generation Linux zombie retained by a non-reaping container
  parent as exited after handoff teardown, while preserving PID-reuse and
  inaccessible-process safeguards.
- Trust only the exact GitHub Actions workspace while the Linux release
  container archives the checked-out release commit.
- Build the common Linux asset in one immutable runtime on both independent Forges.
- Materialize the release commit at the same canonical build root on both Forges.
- Remove checkout paths and installer timestamps from native release payloads.
- Refresh Hatchling and Nox to their latest stable releases.

## [2.0.25] - 2026-08-11

### Fixed

- Preserve the active virtual-environment interpreter during hosted GitHub release validation.
- Normalize ephemeral release signing keys so GitLab file variables without a terminal newline remain valid OpenSSH inputs.
- Preserve complete provider-owned signing-key files so Windows OpenSSH retains their secure ACLs.

## [2.0.24] - 2026-08-11

### Changed

- Publish the accepted terminal reliability contract as an independent,
  provider-native release on GitLab and GitHub.
- Keep release identity, installation, and runtime acceptance bound to one
  verified source tree while preserving the failed v2.0.23 records.
- Replace the repeatedly extracted one-file executable with one complete,
  manifest-bound native bundle. Installation prewarms the staged bundle before
  payload mutation, and handoff, rollback, recovery, purge, and signed assets
  now share its exact recursive inventory.
- Install a fresh payload or hand off from one verified current-native runtime;
  reject every incompatible installation before mutation.
- Keep one manifest-owned rollback and recovery model. Remove version-specific
  inventories, interpreter entrypoints, migration paths, and bypass switches.
- Keep specifications, tests, documentation, and the executable on the same
  provider-portable runtime contract.
- Present human CLI status, diagnosis, installation, reload, and uninstall
  results as concise aligned pages while retaining the stable JSON interface.
- Require statement and branch coverage above 95 percent for every semantic
  runtime package, and keep successful Git admission hooks silent.
- Remove proxy-owned ordinary-request concurrency ceilings, provider-route queues,
  and route serialization. Codex owns per-session fan-out and each provider owns
  its actual quota; the proxy retains only lifecycle drain accounting and
  provider-scoped cooldown after an observed HTTP 429.
- Reconstruct the installed product as one native `codex-responses-proxy` command
  under a standard `src/` package, with semantic `cli`, `lifecycle`, `protocol`,
  `providers`, `relay`, and `service` owners. Repository-only release and Forge
  tooling is no longer shipped as product runtime.
- Retain exact read-only provider model-catalog routes and close connections for
  local rejections emitted before a request body is consumed.
- Stop serializing a healthy provider route. Per-route admission was fixed at
  one exchange since the UCloud upstream was returning HTTP 429; that upstream no
  longer rate-limits, and on the live listener every route acquisition reported
  `active=1/8`, so the process-wide bound was never the binding one. Holds of 23
  to 69 seconds queued behind each other for up to 115 seconds without denying
  anything, which is invisible to every counter and visible only as latency to a
  client carrying its own deadline. The per-route width is now derived from the
  process-wide limit, so one route may hold at most half of process capacity and
  a second route always retains at least as much as the busiest route holds.
- Make the per-route width a validated operator setting,
  `CODEX_RESPONSES_PROXY_RESPONSES_MAX_PER_ROUTE`, bounded `1..4096` and rendered
  into the supervised unit. It was previously the only admission bound that was a
  source constant. Setting it to `1` restores the previous strict single-flight
  behavior without a new release, which is the recorded remedy if a provider
  begins rate-limiting again: because a provider cooldown is recorded only after
  an exchange returns, up to one route width of same-route requests can reach a
  newly rate-limiting provider before the first failure closes the cooldown for
  the rest.

### Fixed

- Bind native handoff teardown to the PID generation captured at authenticated
  health. Windows now releases every mapped bundle module before payload
  removal even when argv becomes unreadable during exit, while PID reuse remains
  fail-safe.
- Make hosted Git fixtures independent of the machine's default branch.
- Retain and terminate every authenticated native handoff successor before
  releasing its temporary payload, including when process inventory misses it.
- Derive commit-subject verification from the first integration ref available as a HEAD ancestor in
  the current checkout. Local Work Lanes still prefer `candidate/dev`, while
  GitLab and GitHub tag checkouts no longer require a forbidden remote candidate
  ref.
- Tolerate only transient Windows mapped-module locks while native handoff
  fixtures remove their verified temporary payload, preserving bounded failure
  when a lock persists.
- Normalize the host `commonpath` result before Windows bundle containment
  comparison and keep POSIX symlink materialization on compatible filesystems.
- Compare resolved native-bundle containment through the host filesystem's
  canonical path identity. Windows no longer rejects an internal member whose
  resolved path differs only by case, while real escapes remain fail-closed.
- Preserve the terminal newline when GitHub materializes an OpenSSH private-key
  text secret, and report the actionable OpenSSH rejection without a Python
  traceback.
- Validate release preparation from each Forge's own tag namespace. A GitLab
  tag pipeline no longer executes a GitHub-history assertion; cross-Forge
  consistency remains a read-only post-publication audit.
- Preserve live Responses bytes, including encrypted reasoning and collaboration
  control data, until Codex completes the current turn. Strip provider-bound
  ciphertext and identifiers only when a later request replays prior output,
  restoring non-empty subagent task delivery without weakening `store=false`.
- Bundle every native service adapter and keep expected failures concise, with
  no traceback, warning, module path, or private path.
- Discover process identity through bundled `psutil`, not host command parsers.
- Commit a prepared handoff before returning HTTP 202, so controller loss cannot
  strand the successor.
- Keep repository hooks portable and Python package coverage above 95 percent.
- Reject an upstream stream whose replay envelope cannot be projected safely,
  returning one bounded retryable error instead of forwarding an unproved
  provider-portable structure into the client conversation.
- Publish GitLab assets and its formal Release without querying GitHub. Each
  Forge now completes its own build, signature, asset, and Release workflow
  independently.
- Give a packaged successor up to 60 seconds to assume the listener during
  native handoff acceptance, removing the Windows startup false failure while
  preserving a bounded deadline.
- End the connection on a local response the listener emits before it reads the
  request body. Because the listener speaks HTTP/1.1, a closed-route rejection,
  an unsupported-method rejection, or the drain toggle previously left the
  unread body in the socket and then parsed it as the next request line, so one
  refused request produced two responses: the intended 404 and a spurious
  `400 Bad request syntax` synthesized from the caller's own JSON. A client
  reusing that connection lost its next request. A response emitted after the
  body is consumed still keeps the connection reusable.
- State the provider route table once in the specification. The Responses
  admission requirement restated the routing rule and still claimed that only
  `/v1/responses` targets resolve and that a non-Responses endpoint is rejected,
  which the admitted read-only `GET /<provider>/v1/models` route had made false.
  Routing is now owned by the route requirement alone, so a future admitted path
  cannot recreate the contradiction.
- Name the provider route and both admission limits in the local queue-timeout
  error instead of the process-wide concurrency gauge. A saturated
  single-flight route now reports which route is busy and that its own limit is
  one, so the message can no longer be read as eight concurrent requests when
  only one is in flight.
- Bound one streaming turn by the configured upstream timeout as a total
  wall-clock deadline, and release an upstream connection once its stream is
  abandoned or replaced. A stalled upstream that holds its socket open can no
  longer keep a provider-route admission slot past that deadline, which
  previously degraded into an unbounded series of per-read idle timeouts.
- Advertise `Retry-After: 5` on the local queue-timeout 503 and document the
  symptom. The response is retryable but its release time is bounded only by the
  total upstream stream deadline, so the hint is a deliberate floor rather than
  the transient-fault `Retry-After: 3` used by the upstream exhaustion paths.
- Document how to actually apply the queue-timeout knob when legitimate long
  turns keep exhausting the wait. The installed native unit pins the
  install-time value, so exporting
  `CODEX_RESPONSES_PROXY_RESPONSES_QUEUE_TIMEOUT` in a shell never reaches a
  supervised listener; re-rendering the unit is the supported path.
- Derive the default local queue wait from the total upstream stream deadline
  instead of restating an unrelated shorter constant. A request queued behind a
  route-slot holder is no longer denied while that holder is still inside its
  own deadline, which a census of the live logs measured as the cause of a
  10.2 percent denial rate: the median denied request needed only 24 seconds
  more than the old wait allowed. The operator override and its validated
  bounds are unchanged, and per-route admission stays single-flight.
- Add the closed, read-only `GET /<provider>/v1/models` compatibility route
  for DMXAPI, UCloud/Azure, and AIHubMix. Catalog requests retain client
  authentication and relay their selected upstream response exactly once,
  without entering Responses replay projection, admission, cooldown, retry, or
  recovery.

## [2.0.7] - 2026-08-02

### Changed

- Retain the signed `v2.0.6` tags and failed hosted GitLab jobs as immutable
  evidence. `v2.0.6` was not eligible for installation; `v2.0.7` is the
  forward-only publication candidate carrying the portable coverage repair.

### Fixed

- Exercise the successful Darwin native-argument parser with a synthetic
  `sysctl` contract on every host, including incomplete-payload rejection, and
  verify the Darwin default state root without depending on the CI host. Linux
  quality jobs therefore retain branch coverage above 95 percent while real
  process integration remains Darwin-only.
- Render launchd test expectations with native path semantics and reuse the
  already-collected process command inventory on Windows and Linux. Windows
  handoff verification no longer launches one PowerShell/CIM query per host PID,
  while Darwin retains native argv identity and every signal path still
  revalidates the live PID immediately before mutation.
- Serialize active Responses exchanges within each configured provider route
  while preserving cross-route concurrency inside the existing global bound.
  A queued request rechecks provider cooldown before remote I/O, closing the
  concurrent burst window after an upstream HTTP 429 without adding retries.
- Run the native Darwin process-argument integration contract only on Darwin;
  Linux CI no longer invokes a nonexistent `sysctl` symbol through a mocked
  platform value.

## [2.0.5] - 2026-08-02

### Fixed

- Preserve exact macOS process identity by reading native process arguments
  instead of reparsing the lossy `ps` command string. Installed paths containing
  spaces are now discovered, handed off, and terminated by exact resolved
  entrypoint identity.
- Bootstrap the package root before a watchdog launched as a direct script
  imports the runtime package. Rename runtime modules that collided with the
  Python standard library, removing the collision class rather than retaining a
  bootstrap-only workaround.
- Persist watchdog pre-logging failures to a bounded product-state stderr file
  and create its parent directory before launchd registration, so first-install
  crash loops are observable instead of silently discarded.
- Verify private GitLab Release assets through the authenticated `glab api`
  transport while retaining byte-for-byte cross-Forge asset comparison.
- Replace ambient PATH and user-site quality tools with a repository-owned,
  `uv.lock`-pinned `.venv`; both Forge projections invoke the same gate, and
  statement and branch coverage remain strictly above 95 percent.

## [2.0.4] - 2026-08-02

### Fixed

- Admit the exact installed v2.0.0 protocol-v2 projection, including deployments
  created before `release-install-state.json` was finalized, while retaining
  canonical receipt, release, full-inventory, per-file digest, serving aggregate,
  and optional installed-state verification. Upgrade rollback restores both the
  retired `replay/event.py` byte and the original absence of finalized state.
- Make port 8792 the single runtime default without making it a fixed port.
  Installer, control, and uninstall `--port` options and
  `CODEX_RESPONSES_PROXY_PROXY_PORT` remain authoritative explicit overrides;
  production code is checked against copied 8791 or 8792 literals.

## [2.0.3] - 2026-08-02

### Fixed

- Keep provider and request-fingerprint cooldown deadlines monotonic: a later
  concurrent failure with a shorter delay can no longer replace a still-active
  longer deadline and reopen upstream traffic prematurely.

## [2.0.2] - 2026-08-02

### Changed

- Retain the signed `v2.0.1` tags and their failed hosted jobs as immutable
  evidence. No `v2.0.1` provider Release was published or installed; `v2.0.2`
  is the forward-only publication candidate carrying the repair.
- Rename the product and Python namespace from the DMX-specific Codex DMX
  Proxy to Codex Responses Proxy. The data plane now serves ordinary Responses
  endpoints through a provider manifest, so adding a gateway is a bounded
  provider-policy change rather than a product-wide special case.
- Make the product boundary explicit and enforceable: AIGW owns credentials,
  endpoint selection, and client projection; the proxy owns only Responses
  compatibility, its released payload, native supervision, status, and
  same-payload reload. Installation and removal no longer read, rewrite, or
  restore Codex or AIGW configuration.
- Replace the legacy Codex-private runtime layout and DMX-specific service
  identity with portable product-owned data, state, log, and supervision
  locations on macOS, Linux, and Windows.
- Remove the unscoped `/v1` compatibility route and runtime provider-manifest
  override. The release-owned manifest is now the sole provider authority, and
  every request selects an explicit `/<provider>/v1` namespace.
- Supersede the provider-specific commit-history rewriting model recorded for
  1.0.29. Version 2 uses one immutable, contributor-signed commit graph on both
  Forges; only native tag and Release actors are Forge-specific, and all
  identity and trust inputs remain external to product source.

### Fixed

- Select GitHub's provider-native release chronology in every metadata-test
  branch, including an already-tagged release checkout. This preserves strict
  canonical GitLab history checks while preventing the `v2.0.1` GitHub tag job
  from misclassifying provider-external tags and emitting a traceback.
- Bind the loopback listener without a reverse-DNS/FQDN lookup. Listener
  admission no longer stalls on hosts whose local DNS is slow or unavailable,
  including hosted macOS verification runners.
- Select supported Python 3.12, 3.13, and 3.14 lines in hosted CI instead of
  pinning platform-specific patch builds that are not published for every
  runner image.
- Project successful non-stream Responses atomically with the same
  provider-neutral ciphertext rules as SSE, and fail locally before downstream
  commitment on empty, truncated, malformed, failed, or otherwise non-terminal
  HTTP 2xx bodies.
- Reject empty Responses request bodies and ambiguous provider request targets
  before upstream I/O. Only exact `/<provider>/v1/responses` routes with an
  optional query are admitted.
- Replace the DMX-shaped registry interface with one optional `WirePolicy`
  boundary and admit request-changing `response_failed` recovery only from
  structured error fields, never incidental human-readable prose.
- Relay an upstream HTTP 429 after exactly one upstream call, preserve its body
  and eligible headers, and apply a bounded process-local cooldown only to that
  provider instead of multiplying throttling through the generic retry loop.
- Reduce the default Responses concurrency from 64 to 8 as a conservative burst
  guardrail. The validated environment override remains available; this default
  does not claim any provider's unpublished quota.
- Preserve the payload-free Codex 0.146 `compaction_trigger` request control
  through provider-portable replay projection, while continuing to reject
  unknown control fields before upstream I/O. This prevents short conversations
  from failing at their first automatic remote-compaction boundary.
- Preserve valid replay semantics without changing Codex JSONL, SQLite,
  historical messages, stored item identifiers, or model metadata. Provider
  neutral projection now owns the single replay grammar; the DMXAPI policy owns
  only exact HTTP 477 classification, one byte-identical retry of the current
  projected attempt, cooldown identity, and terminal 503 normalization.
- Include the provider manifest in every released payload, digest, handoff,
  installation, and recovery identity so runtime behavior cannot drift from
  the admitted release.

## [1.0.45] - 2026-07-31

### Fixed

- Preserve correctly paired function and custom-tool history when a tool
  returned no textual output by projecting one explicit empty-result marker in
  the outbound request copy, while retaining the local rejection of empty
  ordinary dialogue and every malformed or unpaired replay shape.

## [1.0.44] - 2026-07-30

### Fixed

- Project textual assistant and synthesized-agent history through the
  provider-neutral Easy Input Message string carrier, preserve refusal text,
  strip output-only metadata, and keep instruction, user, and tool content on
  input grammar so third-party Responses validators do not receive incomplete
  output-message hybrids.
- Preserve the same assistant carrier through the bounded DMX empty-response
  retry and insert explicit portable markers for root-only agent or tool
  ciphertext instead of emitting empty replay items.
- Record AIGW route state as schema v3 with an explicit `dmxapi`, `ucloud`, or
  `aihubmix` provider route and its matching scoped loopback endpoint. Keep the
  unscoped `/v1` URL bounded to direct-Codex compatibility, migrate schema-v2
  state only through `adopt-aigw`, and parse scoped custom ports structurally.

## [1.0.43] - 2026-07-30

### Fixed

- Project every Responses replay request onto a provider-portable grammar,
  removing stored item identifiers, reasoning/search state, and opaque agent or
  tool ciphertext without changing Codex conversation storage.
- Add fixed, isolated loopback routes for DMXAPI, UCloud/Azure, and AIHubMix;
  keep DMX HTTP 477 recovery and cooldown scoped to DMXAPI.
- Sanitize streamed opaque output, reject unproved replay structures locally,
  validate upstream overrides as credential-free HTTPS origins, and isolate
  test-only loopback upstream injection from the released runtime.

## [1.0.42] - 2026-07-30

### Fixed

- Align all canonical recovery contracts with the released two-projection
  identity model: rollback serving identity plus committed candidate manifest.
- Admit each provider signing key once per complete history projection instead
  of starting a Keychain-backed agent for every rewritten commit.

## [1.0.41] - 2026-07-30

### Fixed

- Verify recovery as two simultaneous projections: the old listener's frozen
  serving identity and the newer candidate manifest already committed on disk.
  This makes preserved cross-version transactions recoverable without weakening
  snapshot, process, or publication checks.

## [1.0.40] - 2026-07-30

### Fixed

- Admit the exact pinned quality-tool semantic version when stable executables
  append space-delimited informational build metadata.
- Reject different versions and misleading prefixes without weakening the
  repository-owned quality gate.

## [1.0.39] - 2026-07-30

### Fixed

- Limit the shell executable-lookup fixture to POSIX hosts while retaining the
  complete Windows product matrix, so Windows does not misinterpret POSIX
  executable-bit semantics as a product failure.

## [1.0.38] - 2026-07-30

### Fixed

- Validate the quality gate through its semantic owner instead of requiring an
  obsolete private shell pattern, preventing a correct exact-version resolver
  from failing release metadata verification.
- Run GitLab Debian dependency bootstrap explicitly noninteractively and
  quietly, eliminating debconf frontend fallback warnings from release logs.
- Validate protocol-v2 upgrade requests against the complete committed
  successor payload rather than the old listener's frozen runtime identity, so
  a real cross-version handoff no longer fails with HTTP 409.
- Add an explicit, publication-gated recovery rollback and a separately
  authorized verified-listener bootstrap. A damaged recovery remains retained;
  bootstrap failure restores the prior payload and must prove the prior runtime
  rather than claiming success.
- Resolve bare quality-tool commands by the exact required version across PATH,
  preventing an outer proof runner's virtual environment from silently
  substituting its own Ruff or ty while preserving explicit CI tool paths.

## [1.0.36] - 2026-07-30

### Fixed

- Close failed handoff HTTP responses explicitly and confine intentional peer
  disconnect handling to the loopback test server, eliminating the leaked
  `ResourceWarning` and `socketserver` traceback seen in otherwise successful
  Python 3.14 and GitLab jobs.
- Make the canonical Python runner fail on warnings, unhandled traceback text,
  and `socketserver` exception banners; compile through an isolated bytecode
  prefix, disable retained Ruff caches, and declare the GitLab container's pip
  root-user policy explicitly.
- Use the same compile-and-test entrypoint across Python 3.12, 3.13, and 3.14 on
  GitLab, GitHub macOS, and GitHub Windows so green hosted jobs also prove clean
  diagnostic output.

## [1.0.35] - 2026-07-29

### Fixed

- Make one-time legacy bootstrap accept only digest-verified historical
  schema-1/2 projections, derive the retired entrypoint from that same proof,
  and bind quiet-window and termination checks to the old listener path rather
  than the new semantic-package entrypoint.
- Replace native supervision after the old listener exits and before successor
  proof. A failed successor now restores old owned bytes, old supervision, and
  accepting historical runtime proof; an unproven restoration fails explicitly.
  Force mode still cannot bypass manifest or process-identity verification.
- Validate types with current stable `ty 0.0.65` across local and both Forge
  quality gates.

## [1.0.34] - 2026-07-29

### Fixed

- Align real handoff successor observation with the runtime contract: an exact
  positive-PID successor remains valid after it advances from the transient
  `serving` state to the stable `finalized` state.
- Move GitHub's dependency wait to a bounded read-only hosted gate so the
  repository's sole trusted runner remains available for tag verification.
- Keep Git tag proof authentication provider-neutral: isolated fetches now use
  only the explicitly supplied remote transport instead of injecting `glab` as
  an implicit credential helper.

## [1.0.32] - 2026-07-29

### Fixed

- Restore the exact annotated GitHub tag object after checkout and bind its
  peeled commit before tag verification or Release publication.

## [1.0.31] - 2026-07-29

### Changed

- Close the released-source admission race by checking clean state before live
  publication verification and again during admission, then binding and
  rechecking `HEAD`, tag object, tag commit, tree, object format, and immutable
  Git blobs before the one-use payload capability is minted.
- Require exact Python `argv[1]` process identity before watchdog or listener
  termination, re-read identity before signalling, and boundedly prove the
  original identity exited. Uninstall now proves native-service absence before
  payload mutation; purge removes only manifest-owned files, preserves unknown
  content, and reports incomplete cleanup with a nonzero exit.
- Replace the flat split package with the single semantic `codex_dmx_proxy`
  product root and make the serving inventory and digest one release-owned
  contract.
- Limit retired-layout migration and rollback to files proved owned by the
  previous manifest; preserve unknown contents and remove only empty retired
  directories.
- Make complete provider commit provenance a release invariant. GitLab now uses
  `Yang HENG <heng.yang.ds@hotmail.com>` and GitHub uses
  `Yang HENG <hengyang.2003@tsinghua.org.cn>` for both author and committer on
  every commit reachable from `main`; every such commit is SSH-signed and must
  be reported as `Verified` by its Forge.
- Replace signature-stripping identity rewriting with an isolated, leased DAG
  rebuild that preserves each source tree, parent topology, message, author
  date, and committer date while re-signing every commit. Dual-Forge parity now
  rejects an unsigned commit or a non-provider author/committer anywhere in the
  reachable history.
- Enforce combined, statement-only, and branch-only coverage independently at
  95%, derive the Python quality scope from one source inventory, and remove
  installed-control legacy bootstrap residue.

### Fixed

- Give every GitLab release-stage checkout complete provider history, so exact
  tag verification and Release publication enforce the same chronology as the
  main metadata gate.
- Normalize canonical tag creation timestamps to UTC before comparing them
  with Changelog release dates, so a signed tag created across local midnight
  preserves the repository's UTC release chronology.
- Give the real rolling-handoff integration proof enough hosted-runner margin
  to observe the successor without weakening its exact identity checks.

## [1.0.28] - 2026-07-29

### Changed

- Establish `pyproject.toml` as the Python metadata and quality configuration
  carrier while keeping `VERSION` as the sole release-version owner. Add one
  repository-owned Ruff, formatting, type, public-docstring, code-size, and
  product branch-coverage gate plus Python 3.12/3.13/3.14 regression matrices.
- Make source-side `install.py` the sole payload-mutation entry. It now requires
  an in-repository proof of both provider-native signed tags, required CI, and
  formal Release records, then independently admits the clean exact signed tag
  under an external anchor. Immutable Git blobs move through an opaque one-use
  release capability into a private rollback transaction with a canonical
  receipt, manifest, aggregate serving identity, installed-release state, and
  explicit recovery hold.
- Remove release archives, working-tree stages, installed-control upgrades, and
  controller-only partial applies from supported installation surfaces.
  Installed control retains read-only evidence, route operations, and
  same-installed-payload reload; a different release is installed only by the
  source-side transaction.
- Bind fresh install, protocol-v2 handoff, rollback, and post-operation evidence
  to release, aggregate serving-payload digest, release-receipt digest, manifest
  digest, and accepting listener state. Unknown committed outcomes are preserved
  as `recovery_required` rather than reported as success.
- Restrict `--allow-legacy-bootstrap` and `--force-legacy-bootstrap` to the
  source-side first replacement of a verified pre-v2 listener. Neither flag is
  an installed-control reload or a normal protocol-v2 operating mode.

### Fixed

- Install Git and OpenSSH in every GitLab Python and quality job that executes
  signed-release-source tests, and accept both supported `ty 0.0.56` version
  output forms. This closes the hosted-only gap exposed by the failed
  `v1.0.27` tag pipeline without weakening or skipping the signing tests.
- Recover only the exact third-party Responses `Invalid 'input'` union
  validation contract with one strictly smaller, network-only current-dialogue
  request. The recovery retains the latest system, developer, and user
  messages in their original order, preserves top-level instructions, removes
  stale provider bindings, and never chains into another retry policy.
- Isolate this compatibility policy behind a dedicated pure-policy module, with
  bounded value-free diagnostics, exact call/output pairing checks, and stable
  terminal counters. Structural diagnostics erase unknown labels and values and
  bucket collection sizes before hashing; recovery events still report exact
  byte lengths and retained/dropped item counts without recording their values.

## [1.0.26] - 2026-07-27

### Fixed

- Normalize exact replayed `output_text` blocks to the request-side
  `input_text` representation during the bounded HTTP 477 empty-response
  fallback. Unknown, enriched, image, and encrypted content remains rejected
  without a fallback replay.
- When exact stale search items make the semantic-preserving projector reject
  otherwise representable history, fall back once to all preceding system and
  developer instructions plus the final user message. Arbitrary unknown or
  unrepresentable history and state after that user message remain rejected.
- Reject a stale pending-release date before signing a release tag, so an
  offline release preparation cannot create a tag that will fail Forge
  provenance checks.
- Treat the exact DMX/OpenAI-shaped HTTP 400 `invalid_prompt` response whose
  message is `Request blocked` as a bounded historical-replay rejection. It now
  uses the existing strictly shrinking, tool-pair-safe recovery path; unrelated
  `invalid_prompt` responses remain terminal and unchanged.

## [1.0.25] - 2026-07-23

### Added

- Add one semantic-preserving compatibility attempt after an exact DMX HTTP 477
  `empty_response`. The original sanitized request remains the first upstream
  body; the fallback preserves message phases and ordered function/custom-tool
  calls and outputs, and fails closed on unknown or unrepresentable history.
- Add a policy-versioned, TTL- and capacity-bounded cooldown keyed by the
  sanitized original request, without retaining request content or exposing
  fingerprints in runtime evidence.
- Add protocol-v2 listener handoff with explicit `PREPARE`, `READY`, `COMMIT`,
  `SERVING`, `FINALIZE`, and `ABORT` phases. POSIX transfers the listener with
  `pass_fds`; Windows transfers `socket.share()` bytes only through the child
  control pipe and restores them with `socket.fromshare()`.
- Configure Linux, macOS, and Windows candidate verification for Python 3.12,
  3.13, and 3.14. Windows execution remains a CI evidence gate, not physical
  Scheduled Task host acceptance.
- Add the portable, read-only `governance.py` evidence command to the installed
  payload. It reports only the existing manifest, listener, route, and runtime
  evidence; it does not inspect or modify AIGW, Codex history, credentials, or
  the proxy listener.
- Add `scripts/observe-reliability.py`, a source-side, secret-free observer for
  comparable `control.py status --json` snapshots. It separates upstream
  empty-response, upstream 5xx, and `response_failed` bursts from local stream
  failures, drain rejections, listener integrity, and restart boundaries;
  thresholds are explicit, bounded, and tested.

### Changed

- Add deterministic fake-upstream and real-subprocess coverage for first-body
  fidelity, one-shot 477 recovery, cooldown isolation, state transitions,
  rollback, active-flow completion, lease expiry, and repeated POSIX handoff.
- Validate the Windows watchdog lifecycle on a real host: a killed watchdog
  relaunches from the repeating time trigger, uninstall stops the running
  watchdog, and the task runs windowless. Under a real standard-user interactive
  logon the watchdog auto-starts and runs with a non-elevated least-privilege
  token. See [docs/research/windows-real-machine-validation.md](docs/research/windows-real-machine-validation.md).
- Add deterministic offline transport coverage for exhausted pre-content SSE,
  bounded/redacted logging, drain admission rejection, in-flight completion,
  timeout rollback, and fail-open drain-lease expiry.
- Add lifecycle regression coverage for quiet-window admission, busy-window
  refusal without drain, and listener identity changes at the final handoff.
- Add regression coverage for legacy bootstrap admission and its no-downgrade
  boundary when a current listener's atomic drain fails.
- Add regression coverage that the emergency compatibility path still refuses
  unverified payloads.

### Fixed

- Return a standard retryable HTTP 503 with `Retry-After: 3` when the 477
  fallback is unsafe, its one follow-up attempt fails, or an identical request
  is in cooldown, including requests that asked for streaming output.
- Stop the old accept loop before committing a prepared replacement, verify the
  child by PID, transaction, release, source, and manifest, and bound old-flow
  drain. Failed pre-finalize transactions confirm child exit before restoring
  old admission; unconfirmed aborts fail closed instead of risking dual accept.
- Preserve the existing bounded drain/terminate path for the first migration
  from an installed pre-v2 `1.0.24` listener, while subsequent v2 reloads and
  upgrades use the transactional handoff.
- Relaunch the Windows watchdog when the watchdog process itself is killed. The
  scheduled task's `RestartOnFailure` only reacts to a failed task launch, not to
  the launched watchdog being terminated later, so on a real host a killed
  watchdog was never brought back until the next logon. The repeating
  `TimeTrigger` now fires every minute; paired with `IgnoreNew`, a re-fire is a
  no-op while the watchdog is alive and relaunches it when it has died.
- Stop the running Windows watchdog during `uninstall`. `schtasks /delete` removes
  only the task definition, not an already-running instance, so the surviving
  watchdog immediately respawned the proxy after uninstall stopped it. Uninstall
  now terminates the watchdog matched to this install's own launcher and script
  paths before removing the task.
- Run the Windows watchdog windowless. The former `cmd.exe /c` launcher kept a
  visible console window for the whole watchdog lifetime because it waits on the
  windowless child; the task now runs a generated `.pyw` bootstrap directly with
  `pythonw.exe`, so no console is allocated.
- Remove pre-retention `reject-*.json` raw request captures during installation
  and payload refresh, while preserving the bounded, redacted operational logs.
- Add a narrow, transactional controller-only lifecycle apply path for an
  already-running, drain-capable listener. It refuses any source change outside
  `control.py`, verifies and updates the manifest while the existing listener
  remains in normal admission, leaves active Responses streams untouched, and
  reports the installed controller SHA-256.
- Converge CI to one repository-scoped GitHub runner and one separate
  project-scoped GitLab runner. GitHub verification and release now share the
  `codex-dmx-proxy-github-macos-arm64` registration, while GitLab jobs require
  the dedicated `codex-dmx-proxy-gitlab-ci` tag.
- Start the formal `1.0.22` source train instead of adopting the previously
  installed `1.0.21` candidate as a release: its payload was recoverable, but
  it lacked source-repository provenance and was therefore not publishable.
- Record the aggregate serving-payload SHA-256 captured when the listener loaded
  the exact same-root executable module set,
  so loopback health distinguishes a new on-disk deployment from a running old
  process.
- Replace the single-sample reload gate with an atomic loopback drain barrier.
  It rejects new Responses requests while admitted work finishes, requires the
  same listener to report `draining=true` and `active_responses=0` before
  replacement, and fails open through a bounded lease if lifecycle control
  disappears.
- Wait for a bounded zero-active quiet window before closing admission for a
  normal reload or upgrade. A busy listener now remains fully serving and the
  lifecycle command refuses without emitting a burst of maintenance 503s.
- Bootstrap the first upgrade from a pre-drain listener only after explicit
  operator authorization and a narrowly scoped two-sample, five-second idle
  window from the same verified PID. It refuses on new activity, health loss,
  timeout, or PID change; all subsequent lifecycle actions use atomic drain.
- Restrict an emergency forced legacy bootstrap to separately authorized
  upgrade-only use after manifest integrity and single-listener verification;
  ordinary reload never receives this interruption path.
- Return retryable HTTP 503 with `Retry-After: 3` when all pre-content SSE
  reconnect attempts are exhausted, rather than returning an empty successful
  stream that the client must classify as a disconnection.
- Bound and rotate proxy and watchdog logs, redact secret-shaped diagnostic
  values, remove query values from logged request paths, and retire macOS
  launchd stdout/stderr sinks that created unbounded parallel logs.

## [1.0.15] - 2026-07-18

### Fixed

- Pin GitLab release-tag identity and signer in a provider-native tag command,
  preventing a GitHub conditional Git identity from creating unverifiable
  GitLab provenance.

## [1.0.14] - 2026-07-18

### Added

- Expose a loopback-only, secret-free runtime reliability snapshot through
  `control.py status --json` and `GET /healthz`, with counters for stream
  outcomes, bounded recovery, replay sanitization, and upstream classes.
- Add a read-only dual-forge parity auditor that verifies tree parity,
  provider-specific identities and signatures, and branch/worktree hygiene.

### Changed

- Add bounded local-hop coverage for pre-content `response.failed` recovery,
  premature EOF recovery, and the no-retry-after-commit boundary.

### Fixed

- Remove request-body, header, and rejected-payload capture paths so local
  diagnostics retain only bounded classifications, identifiers, and byte counts.

## [1.0.13] - 2026-07-17

### Changed

- Added regression coverage that proves GitHub tag creation invokes the
  configured SSH signing program instead of calling `ssh-keygen` directly.

### Fixed

- Make the GitHub-native tag command use the workstation's configured SSH
  signing program rather than bypassing its Keychain-aware signing bridge.

## [1.0.12] - 2026-07-17

### Changed

- Added transport regression coverage for dialogue-only recovery, its exact
  retained-message boundary, response telemetry, and retryable exhaustion.
- Added transport-level regression coverage that proves a 477 `empty_response`
  is retried with byte-identical request data before a successful response is
  relayed, and is normalized to 503 only when the bounded retry budget is
  exhausted.
- Added regression coverage for sub-budget failures, impossible target budgets,
  staged reduction, pair integrity, latest-user retention, and fallback-only
  cache-key removal.
- Added independent GitLab and GitHub CI/CD contracts, provider-specific source
  projection, and formal release records. The project is now distributed under
  the MIT License.
- Make every GitLab release-metadata and tag gate force-refresh and prune the
  provider tag namespace before checking release chronology. This prevents a
  shared runner's deleted local tag from creating a false Changelog failure.
- Added an isolated regression fixture that proves `git fetch --tags --force
--prune --prune-tags origin` removes a tag deleted from the remote.
- Require the GitLab release-metadata gate to use complete history before it
  tests an intentionally untagged release fixture, preventing shallow-clone
  history from masking the fixture's historical-release premise.

### Fixed

- After an explicit upstream `response_failed` rejects the bounded pair-safe
  fallbacks, make one final dialogue-only recovery request. It contains only the
  latest developer or system instruction before the active request, where one is
  present, and the latest user request; assistant and tool replay are omitted
  without changing stored Codex history.
- Return retryable HTTP 503 with `Retry-After: 3` after bounded
  `response_failed` recovery is exhausted, rather than returning the upstream
  HTTP 400 as a terminal client validation error.
- Treat the classified DMX HTTP 477 `empty_response` contract as a bounded
  upstream transient. The proxy retries the unchanged request and, only after
  that retry budget is exhausted, normalizes the condition to retryable HTTP
  503 with `Retry-After`; other 477 responses remain visible to the client
  unchanged.
- Apply staged, strictly shrinking pair-safe fallback attempts after an explicit
  upstream `response_failed`, including failures whose original request is
  already below the ordinary compaction ceiling. Each fallback retains the
  latest user context and complete tool call/output pairs.
- Preserve a compacted request during a pre-content SSE reconnect instead of
  reopening the original rejected replay body.

## [1.0.8] - 2026-07-14

### Changed

- Added regression coverage for sub-budget failures, impossible target budgets,
  staged reduction, pair integrity, latest-user retention, and fallback-only
  cache-key removal.

### Fixed

- Apply staged, strictly shrinking pair-safe fallback attempts after an explicit
  upstream `response_failed`, including failures whose original request is
  already below the ordinary compaction ceiling. Each fallback retains the
  latest user context and complete tool call/output pairs.
- Preserve a compacted request during a pre-content SSE reconnect instead of
  reopening the original rejected replay body.

## [1.0.7] - 2026-07-14

### Changed

- Added regression coverage for pair integrity, latest-user retention,
  fallback-only cache-key removal, no-safe-suffix behavior, and unrelated HTTP
  400 rejections.

### Fixed

- When an upstream gateway explicitly returns HTTP 400 with a Responses
  `response_failed` execution error, make up to three strictly shrinking adaptive fallbacks for replay context: remove
  only the oldest contiguous input prefix, preserve the latest user context and
  complete tool call/output pairs, and remove the stale `prompt_cache_key` only
  from fallback requests. Ordinary client-side 400 errors
  remain non-retryable.

## [1.0.6] - 2026-07-14

### Fixed

- Treat upstream HTTP 524 gateway timeouts as bounded, transient failures,
  alongside 429 and 5xx responses.

## [1.0.5] - 2026-07-14

### Fixed

- Formalized original-conversation recovery boundaries: lifecycle operations do
  not require a new conversation, a forced client quit, or session mutation.
- Kept AIGW as the sole owner of marked provider configuration; the proxy owns
  only the data-plane adapter and its local process lifecycle.

## [1.0.4] - 2026-07-14

### Added

- Added a manifest for the installed runtime payload and a narrowly scoped
  listener reload that verifies replacement by the watchdog.

## [1.0.3] - 2026-07-14

### Fixed

- Preserved required `agent_message` encrypted-content blocks while removing
  only replayed reasoning state. This fixes rejected payloads missing the
  required `encrypted_content` field.

## [1.0.2] - 2026-07-14

### Fixed

- Removed only non-replayable local image references at the outbound boundary.
- Preserved custom Windows service parameters across logon.
- Added reversible route control, strict route-drift handling, and AIGW route
  delegation through AIGW's public CLI.

## [1.0.1] - 2026-07-08

### Fixed

- Allowed installation to complete on minimal Linux environments that lack a
  user systemd bus and cron; the required manual persistence step is explicit.

## [1.0.0] - 2026-07-08

### Added

- Introduced the portable loopback Responses compatibility adapter, watchdog,
  platform service adapters, bounded upstream retries, and SSE reconnect
  handling.
