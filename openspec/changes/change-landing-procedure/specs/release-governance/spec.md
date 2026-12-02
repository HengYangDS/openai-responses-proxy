## ADDED Requirements

### Requirement: A Change reaches the Forges through one stated procedure

The repository's contribution guide SHALL state the procedure by which a Change reaches both Forges. That procedure
SHALL run each gate once, ending before a ticket when its quick gates fail, and its full proof SHALL be the complete
product proof. Both Forges' rounds SHALL then start together, and GitHub `dev` SHALL follow the pull request's
`Admission`.

#### Scenario: A Change is ready for its proof

- **WHEN** a Change's head has passed the gates of seconds and, if it touches a dependency input, the dependency-policy
  check
- **THEN** the full proof SHALL be queued once, and no other command SHALL repeat the proof's own sessions for that
  head.

#### Scenario: A gate of seconds fails

- **WHEN** any gate before the ticket fails
- **THEN** no ticket SHALL be queued for that head.

#### Scenario: The two Forges' rounds start

- **WHEN** local `dev` names the proved head
- **THEN** the GitLab `dev` push and the GitHub proposal SHALL start without waiting for each other
- **AND** GitHub `dev` SHALL be published only after the pull request's `Admission` passes on that head.

#### Scenario: GitHub `dev` is pushed first

- **WHEN** a `dev` push to GitHub reaches a head whose pull request has not passed `Admission`
- **THEN** GitHub SHALL refuse the push, and the procedure SHALL NOT treat a failed push as a published `dev`.

#### Scenario: A Change's tasks plan the procedure

- **WHEN** a Change declares its tasks
- **THEN** its tasks SHALL carry the checks that run before the ticket and the hosted checks it waits for, without
  copying the proof's gate list.
