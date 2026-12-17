## MODIFIED Requirements

### Requirement: The installed payload has one current shape

The installed payload SHALL contain one prewarmed native bundle under `bin/`,
its complete manifest, signed-release receipt, and finalized
state. Every payload member path SHALL be a canonical relative path under `bin/`
with no `.`, `..`, empty, absolute or backslash segment.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** Installation SHALL accept only an empty target or one verified current
  native listener whose native supervisor declares the canonical installed
  executable. After candidate projection, installation SHALL remove only regular
  files declared by the verified predecessor manifest and absent from the
  successor manifest. Unknown installation content SHALL remain untouched, and
  rollback SHALL restore the complete predecessor projection.

#### Scenario: An incompatible installation is present

- **WHEN** its manifest, bundle inventory, executable, listener identity, or
  canonical supervisor declaration does not match the admitted shape
- **THEN** installation fails before mutation with one bounded removal action
- **AND** no legacy inventory reader, one-file entrypoint, interpreter
  entrypoint, external launcher, or bypass switch admits it.

#### Scenario: A candidate bundle is admitted

- **WHEN** signed release verification has produced the complete candidate
  inventory
- **THEN** every regular file and mode is verified in staging
- **AND** the staged executable completes a bounded prewarm probe
- **AND** native supervision already declares the canonical installed
  executable
- **AND** only then may the payload transaction replace installed bytes.

#### Scenario: The successor omits a predecessor-owned file

- **WHEN** the verified predecessor manifest owns a regular file that the
  verified successor manifest does not declare
- **THEN** installation removes that file after writing the successor
  projection
- **AND** preserves every unowned file
- **AND** rollback restores the removed predecessor-owned file exactly.

#### Scenario: A payload member path leaves bin/

- **WHEN** a signed inventory, archive inventory or serving digest names a member whose path
  contains `..`, `.`, an empty segment, a leading `/` or a backslash
- **THEN** admission fails before any payload byte is written
- **AND** the refusal reports the payload file set or inventory as invalid.

### Requirement: Native supervision projects the terminal generation

After listener handoff proves the terminal admission owner, installation SHALL
replace the platform-native supervisor with one running watchdog generation
executing that exact payload.

#### Scenario: Complete requirement obligations are evaluated

- **WHEN** this requirement is evaluated for implementation or acceptance
- **THEN** Product runtime identity SHALL be reconstructed
  from the committed, secret-free `runtime-config.json`; operating-system service
  definitions SHALL remain derived projections and SHALL NOT duplicate product
  configuration. A watchdog that starts a listener SHALL retain and poll its
  process handle so an exited child is reaped, and SHALL keep at most one
  running listener child by terminating a retained live child before it
  spawns another. The transaction SHALL remain the
  recovery authority until the configured and running supervisor identity is
  proved. If handoff rolls back, installation SHALL restore the predecessor
  payload and prove native supervision from that payload before closing the
  transaction.

On macOS, installation SHALL bind the exact GUI-domain service, prove any
predecessor watchdog PID has exited, bootstrap the current plist, and re-read
the exact successor PID. Plist registration, executable-path equality, or a
successful platform command alone SHALL NOT establish convergence.

#### Scenario: One runtime carrier projects to native service managers

- **WHEN** a committed payload is installed on macOS or Linux
- **THEN** the watchdog and native-service adapter reconstruct the same exact
  executable, installation root, log root, and service identity from
  `runtime-config.json`
- **AND** launchd or systemd user services contain only the
  native invocation and service-manager metadata
- **AND** no platform definition becomes a second product configuration source.

#### Scenario: An installed macOS watchdog is replaced during upgrade

- **WHEN** candidate payload bytes have committed while an earlier watchdog
  generation is registered
- **THEN** after listener handoff proves the terminal admission owner, the
  installer boots out the exact prior launchd service
- **AND** proves the predecessor PID is absent within a bounded deadline
- **AND** bootstraps the current plist into the exact GUI domain
- **AND** accepts only a distinct running PID returned and re-observed for the
  exact service label
- **AND** leaves the independent terminal listener serving throughout
  replacement.

#### Scenario: A current native runtime is upgraded

- **WHEN** the candidate listener has proved accepting terminal ownership
- **THEN** the native supervisor is replaced by a generation executing the
  candidate payload
- **AND** the transaction closes only after the exact service registration,
  executable, and running generation are proved.

#### Scenario: A watchdog-owned listener exits

- **WHEN** a listener spawned by the resident watchdog reaches a terminal
  process state
- **THEN** the watchdog polls its retained process handle
- **AND** no zombie process remains owned by that watchdog.

#### Scenario: Handoff rolls back before supervisor replacement

- **WHEN** successor handoff fails with a proved rollback outcome
- **THEN** the predecessor payload is restored
- **AND** native supervision is proved to execute that restored payload before
  the transaction closes.

#### Scenario: Launchd cannot prove generation replacement

- **WHEN** bootout, predecessor exit, bootstrap, kickstart, or successor PID
  observation fails or is ambiguous
- **THEN** installation fails with an actionable lifecycle error
- **AND** does not report native supervision as converged.

#### Scenario: An isolated native lifecycle ends

- **WHEN** a noncanonical installation succeeds, fails, times out, or raises
- **THEN** teardown removes the exact service registration and projection path
  used at creation
- **AND** proves every process owned by that exact service has exited
- **AND** leaves the canonical service and listener unchanged
- **AND** the set of noncanonical host service projections has no net growth.

#### Scenario: Purge encounters residual control-root content

- **WHEN** uninstall removes every verified generation and installed-state carrier
- **AND** content without current ownership evidence remains in the control root
- **THEN** purge preserves that content and exits nonzero
- **AND** a later install rejects the nonempty root before claiming a payload transaction.

#### Scenario: A listener child is alive but not yet listening

- **WHEN** the resident watchdog finds no listener on its port while a child it
  spawned is still running
- **THEN** it terminates that child before spawning a new one
- **AND** at most one listener child remains alive.

### Requirement: Handoff control receipt is bounded

The handoff control endpoint SHALL read a declared envelope of at most 32 KiB
within five seconds, SHALL NOT read beyond its declared length, and SHALL refuse a
zero or absent declared length with HTTP 400.

#### Scenario: A controller stalls while it sends the envelope

- **WHEN** a handoff control request declares a body that does not arrive
  completely within five seconds
- **THEN** the proxy answers HTTP 408, closes that connection and starts no
  handoff
- **AND** the serving listener keeps its process identity and admission.

#### Scenario: A control request declares no body length

- **WHEN** a handoff control request has no `Content-Length` or declares zero bytes
- **THEN** the proxy answers HTTP 400
- **AND** no handoff starts and the connection closes.
