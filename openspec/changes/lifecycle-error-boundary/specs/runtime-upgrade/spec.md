## ADDED Requirements

### Requirement: A damaged lifecycle input is one classified lifecycle error

Every public lifecycle entry point SHALL report a damaged, unreadable or
malformed lifecycle input as one `InstallError` naming the file or step, or as
the `invalid`, `degraded` or `recovery_required` state the specification
defines. Operating-system, decode, type, archive and subprocess failures SHALL
NOT escape as an unhandled exception.

#### Scenario: Stored bytes are not readable as their declared format

- **WHEN** a release archive is zlib-corrupt or a rendered launch-agent plist
  is not well-formed XML
- **THEN** the lifecycle boundary raises one `InstallError` naming the file or
  archive step
- **AND** no `zlib.error` or `ExpatError` escapes.

#### Scenario: The installed manifest is not readable

- **WHEN** the installed payload manifest is not valid UTF-8 or not a JSON
  object
- **THEN** payload verification reports the manifest unavailable
- **AND** no `UnicodeDecodeError` or `JSONDecodeError` escapes.

#### Scenario: A native supervision command fails

- **WHEN** `plutil -lint` or `systemctl --user daemon-reload` exits nonzero
- **THEN** the supervision step raises one `InstallError` naming the command
  and its exit status
- **AND** no `CalledProcessError` escapes.

### Requirement: Lifecycle state is classified when its selector or journal is corrupt

`status` SHALL report a corrupt generation selector as an `invalid` state,
`installed_names` SHALL treat that selector as not installed, and the journal
reader SHALL raise one `InstallError` naming the journal when its `state` or
`phase` is not a string. The next step named for an `invalid` state SHALL NOT
be `doctor`.

#### Scenario: The generation selector or journal is corrupt

- **WHEN** the generation selector cannot be decoded or names a missing
  generation, or the journal's `state` or `phase` is a JSON array
- **THEN** `status` reports an `invalid` state, `installed_names` returns
  false, and the journal reader raises one `InstallError` naming the journal
- **AND** the next step returned is not `doctor`.

### Requirement: Lifecycle validators reject undecodable paths, temporaries and anchors before use

A lifecycle relative-path validator SHALL reject a NUL byte. The temporary
name parser SHALL treat an out-of-range PID or a temporary that vanished
during the scan as not one of this product's temporaries. Signature
verification SHALL hash the trust anchor from the same bytes it gives the
verifier.

#### Scenario: A path or temporary name is not admissible

- **WHEN** a relative path contains a NUL, a temporary name carries a PID out
  of the operating system's range, or a temporary disappears before it is read
- **THEN** the validator rejects the path or ignores that temporary as foreign
- **AND** no `ValueError` or `OverflowError` escapes.

#### Scenario: The trust anchor is recorded

- **WHEN** a release is admitted against a trust anchor
- **THEN** the recorded `trust_anchor_sha256` is the digest of the exact bytes
  the signature verifier read
- **AND** the anchor is not read a second time for the digest.

### Requirement: Failure handling reports both causes

Preserving a recovery record or rolling back during failure handling SHALL NOT
replace the original cause. When either also fails, one `InstallError` SHALL
report the original cause and the secondary failure.

#### Scenario: A lifecycle step fails while already handling a failure

- **WHEN** preserving a recovery record or rolling back fails during an
  unknown handoff outcome or an upgrade failure
- **THEN** the original cause and the secondary failure are both reported in
  one `InstallError`
- **AND** the secondary failure does not replace the original cause.
