## ADDED Requirements

### Requirement: Portable roots accept only absolute overrides

The portable data root, state root and log paths SHALL use an environment
override only when it is non-empty and absolute. An empty or relative
`XDG_DATA_HOME` or `XDG_STATE_HOME` SHALL fall back to the default under the
user's home, and an empty or relative `PROXY_LOG` or `WATCHDOG_LOG` SHALL fall
back to the default under the state root, so no root or log path is resolved
against the working directory.

#### Scenario: XDG data home is relative

- **WHEN** `XDG_DATA_HOME` is `relative/data` or empty
- **THEN** the data root is the default under the user's home
- **AND** no path is relative to the working directory.

#### Scenario: The proxy log override is relative

- **WHEN** `PROXY_LOG` is `logs/proxy.log` or empty
- **THEN** the proxy log path is the default under the state root.
