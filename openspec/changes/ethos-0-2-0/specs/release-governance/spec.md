## ADDED Requirements

### Requirement: A release-age exemption is declared by name

The tracked tool configuration's own exemption list SHALL be the one declaration of the pins that skip the release
age for any release, and it SHALL name ETHOS alone; a security fix keeps its own exemption. The supply reading SHALL
follow that list and record the names it applied, and a repository check SHALL fail while the list names another set
or the recorded names differ from it.

#### Scenario: An exempt pin has a new stable release

- **WHEN** the exemption list names a pin and its publisher releases a stable version
- **THEN** the supply reading SHALL admit that release from its publication, whatever the declared age
- **AND** every pin that the list does not name SHALL stay held for the declared age.

#### Scenario: A pre-release is pinned when its stable release appears

- **WHEN** a pin names a pre-release and the stable release of the same version is admitted
- **THEN** the supply reading SHALL name the stable release as the pin's move.

## MODIFIED Requirements

### Requirement: One declared release age fills every resolver

The repository SHALL declare its release age once, in whole hours, as the release-age setting of its tracked tool
configuration. Its fix command SHALL fill the dependency proposal policy's age and each package manager's own age
setting from that declaration, and its check SHALL fail while one of them differs or a setting this
specification does not admit holds or admits releases. A lock that a package manager checks against its age SHALL be refreshed in the change that changes
the age.

#### Scenario: The declared age changes

- **WHEN** the declared age changes and the fix command runs
- **THEN** the proposal policy's root age and uv's setting SHALL hold that number of hours, and npm's setting the
  whole days that cover it
- **AND** the security-fix rule's age SHALL stay zero
- **AND** the check SHALL pass, and a second run of the fix command SHALL write nothing.

#### Scenario: The declared age is zero

- **WHEN** the declared age is zero and the fix command runs
- **THEN** the proposal policy SHALL hold zero hours, and uv's and npm's settings SHALL hold no age.

#### Scenario: A filled age is edited

- **WHEN** a resolver's setting holds another age than the declaration gives
- **THEN** the check SHALL fail, naming that file and the fix command.

#### Scenario: The declaration is not whole hours

- **WHEN** the declaration is absent or written in another unit
- **THEN** the fix command and the check SHALL both refuse, naming the declaration
- **AND** no resolver's file SHALL be written.

#### Scenario: The age changes and a lock is checked against it

- **WHEN** the declared age changes
- **THEN** the same change SHALL carry uv's refreshed lock
- **AND** a package that only the lock pins and that is younger than the age SHALL give way to the newest release
  that has passed it
- **AND** a release that the manifest pins exactly and that is younger than the age SHALL NOT be taken by the
  refresh until it has aged or is exempted as a security fix.

#### Scenario: Another age rule is written

- **WHEN** a package manager's configuration holds another setting that holds or admits releases, other than uv's
  per-package exemption for a security fix
- **THEN** the check SHALL fail, naming the file and the setting.

### Requirement: Dependency updates follow release age and kind

The policy SHALL declare one release age, in hours, for every update it
proposes; only a security fix or an exempt pin skips it. Only minor and patch updates of stable
dependencies MAY merge automatically; toolchains, Actions, images, pre-1.0 and
major versions SHALL need deliberate admission.

Every Change SHALL read its declared supply inputs before it is archived and
move each pin to its
newest admitted stable release under the rules above, and refresh uv's and npm's
locks at the release age.

#### Scenario: The release age changes

- **WHEN** the release age is raised or lowered
- **THEN** one value of the policy changes, written as a whole number of hours,
  and every proposed update follows it
- **AND** repository tests SHALL fail while another rule, a preset, a schedule
  or a package manager's own setting holds or admits releases by another rule
- **AND** they SHALL fail while the security rule is disabled, scheduled, or
  without its advisory source.

#### Scenario: A release is younger than the release age

- **WHEN** the release age is above zero and the newest stable release of a
  pinned input is younger than it, and no advisory names the pinned release
- **THEN** the policy proposes the newest release that has passed the age, or
  none
- **AND** a release whose registry publishes no time stays held, so a refresh
  that takes it first reads its age from the publisher's release record.

#### Scenario: A package is locked only as a transitive dependency

- **WHEN** a package is pinned only by a lock, as a dependency of a declared one
- **THEN** the policy proposes no update for it, and a lock refresh moves it
- **AND** that refresh SHALL apply the declared release age itself.

#### Scenario: A security fix is published

- **WHEN** an advisory affects a locked version
- **THEN** its fixed release is proposed without the release age and ahead of
  queued proposals
- **AND** admission still requires signatures, the current-commit tests and the
  Change's approval.

#### Scenario: A major or pre-1.0 update is available

- **WHEN** a candidate is a major version, a pre-1.0 release, a toolchain, an
  Action or an image
- **THEN** the policy does not merge it automatically
- **AND** a Work Lane admits it with its own evidence.

#### Scenario: A Change reaches its close

- **WHEN** a Change's implementation is complete and its lane is about to
  archive it
- **THEN** its lane reads every declared supply input and each input's newest
  stable release, and moves each pin to its newest stable release that has
  passed the release age or that its exemption admits, under the rules on kind
  above
- **AND** it refreshes uv's and npm's locks in the repository's environment,
  which is what makes each read its declared age, and reads the diff for
  removals as well as moves
- **AND** the refresh SHALL NOT lower a version that a previous change admitted
  younger than the age, such as a security fix
- **AND** a lock-only pre-1.0 or major move SHALL be admitted by the change's
  own evidence
- **AND** it SHALL record the reading it acted on in `docs/evidence/supply-reading.json`, which names every
  declared pin, its version and its release time, and the age it applied
- **AND** the archived head carries those moves, so its proof covers them
- **AND** a newer release still inside the age stays where it is and the next
  Change's refresh reads it again.

#### Scenario: A datasource dates a release by a day

- **WHEN** the datasource that the policy selects for a pinned input reports a release's publication as a date
  without a time, so that its age would run from the start of that day
- **THEN** the policy SHALL read that release's age from its publisher's release record, which states the
  publication time
- **AND** a repository check SHALL fail while a pinned input's datasource dates a release by a day and the policy
  holds no rule that reads it from the publisher.

#### Scenario: A Change closes without a current reading

- **WHEN** a Change's creation is later than the recorded supply reading, or the reading names another version of a
  declared pin, records a move it did not apply, or holds another age than the declaration gives
- **THEN** a repository check SHALL fail, naming the reading's path and `mise run supply`
- **AND** the Change SHALL NOT archive until the reading is rewritten and every move it reports is applied.

#### Scenario: A pin's admitted release cannot run

- **WHEN** a declared pin's newest release past the release age cannot run where the repository's own jobs run, and
  the platform that would run it is stated in the repository's one hold declaration for that pin
- **THEN** the reading SHALL record the pin as held, with the admitted release and the reason, and report no due
  move for it
- **AND** a repository check SHALL fail while a hold names no declared pin, or carries no reason, or the
  recorded reading does not name it.
