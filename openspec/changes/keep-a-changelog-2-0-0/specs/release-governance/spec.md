## MODIFIED Requirements

### Requirement: Changelog is a release-history contract

`CHANGELOG.md` SHALL follow Keep a Changelog 2.0.0 and Semantic Versioning 2.0.0, both pinned in its preamble: one
leading `Unreleased` section, canonical categories, and descending SemVer releases. Within the
selected checkout's `VERSION` horizon, product tags and released sections SHALL correspond one-to-one, except for the
current prepared release. Publication SHALL bind the exact tag, `VERSION`, first released section, and `HEAD`.

#### Scenario: Development continues between releases

- **WHEN** `VERSION` advances beyond the latest product tag
- **THEN** user-visible work SHALL remain under `Unreleased`
- **AND** ordinary development SHALL NOT manufacture dated release history.

#### Scenario: Unreleased work claims a release date

- **WHEN** the `Unreleased` heading carries a date
- **THEN** changelog validation SHALL fail before release preparation or
  admission.

#### Scenario: The preamble does not pin both conventions

- **WHEN** the preamble lacks the pinned URL of Keep a Changelog 2.0.0 or of Semantic Versioning 2.0.0
- **THEN** changelog validation SHALL fail before release preparation or admission, naming the missing convention.

#### Scenario: Release history and Git disagree

- **WHEN** a product tag within the selected release horizon lacks a released section, a historical released
  section lacks its tag, or the selected tag differs from `VERSION`, the first
  released section, or `HEAD`
- **THEN** release admission SHALL fail before construction or publication.

#### Scenario: A release commit is prepared before its tag

- **WHEN** the current untagged `VERSION` has a dated release section
- **THEN** it SHALL be the only untagged released section and the first section
  after `Unreleased`
- **AND** every older released section SHALL already correspond to a product tag.

#### Scenario: A historical checkout retains newer tags

- **WHEN** a shared clone contains product tags newer than the selected
  checkout's `VERSION`
- **THEN** provenance validation SHALL compare tags no newer than that `VERSION`,
  independently of commit ancestry
- **AND** a missing historical tag SHALL still fail validation
- **AND** release preparation SHALL refuse an existing same-name tag even when
  its target is outside the selected checkout's ancestry.
