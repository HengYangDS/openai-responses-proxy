## ADDED Requirements

### Requirement: The changelog preamble names no format version

`CHANGELOG.md`'s preamble SHALL carry the sentence shared by every governed repository, with any line wrapping:
"The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow
[Semantic Versioning](https://semver.org/)." It SHALL carry no version number and no link below either site's root.

#### Scenario: The preamble names a version

- **WHEN** the preamble carries a link below `keepachangelog.com/` or `semver.org/`, a dotted version number, or a
  number written after the name of Keep a Changelog, Semantic Versioning or SemVer
- **THEN** changelog validation SHALL fail before release preparation or admission, quoting what it found.

#### Scenario: The preamble omits the shared sentence

- **WHEN** the preamble does not carry the shared sentence, even if it names both conventions in other words
- **THEN** changelog validation SHALL fail before release preparation or admission, quoting the sentence it needs.

#### Scenario: The sentence wraps differently

- **WHEN** the preamble carries the shared sentence broken across lines at other spaces
- **THEN** changelog validation SHALL accept it.

## MODIFIED Requirements

### Requirement: Changelog is a release-history contract

`CHANGELOG.md` SHALL follow Keep a Changelog, versioned by Semantic Versioning: one leading `Unreleased` section,
canonical categories, and descending SemVer releases. Within the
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
