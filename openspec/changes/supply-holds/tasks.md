# Tasks

## 1. The declared hold

- [ ] 1.1 Add `.config/checks/supply/policy.toml` with the Python hold, and read it in
      `tools/quality/supply.py`: a held row records its admitted release and the reason instead of a move. Done when
      `mise run supply` reports no due move for `python` or `python-release-image` while 3.14.11 is admitted.
- [ ] 1.2 Refuse a hold that names no declared pin or carries no reason, as `supply_hold_unknown:<pin>` and
      `supply_hold_reason_missing:<pin>`. Done when `tests/quality/test_supply.py` covers both refusals and the
      held row, and the whole file passes.

## 2. The return

- [ ] 2.1 Return Python to 3.14.10 at `[tools]`, `mise.lock`, the release image digest and the Changelog, and
      regenerate the projections. Done when `mise install --locked` provides 3.14.10 and the Nox release session
      accepts the asset on it.
- [ ] 2.2 Rewrite the reading. Done when `mise run supply:write` leaves no row with a due move, `mise run supply`
      exits 0, and the reading names the held rows with their reasons.
