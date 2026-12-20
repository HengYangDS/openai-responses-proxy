"""Native builder session argument admission."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pathlib import Path
    from types import ModuleType

    from pytest_mock import MockerFixture


@pytest.mark.parametrize("session_name", ["release_asset", "release", "performance"])
@pytest.mark.parametrize("option", ["--collect-only", "-k"])
def test_native_builders_refuse_an_option_as_the_output_directory(
    session_name: str,
    option: str,
    tmp_path: Path,
    mocker: MockerFixture,
    nox_configuration: ModuleType,
) -> None:
    session = mocker.Mock()
    session.posargs = [option]
    session.error.side_effect = RuntimeError("native builder arguments refused")
    build = mocker.patch.object(
        nox_configuration,
        "_build_native_candidate",
        return_value=(tmp_path, tmp_path / "bundle", tmp_path / "proxy"),
    )
    accept = mocker.patch.object(nox_configuration.verification, "accept")
    measure = mocker.patch.object(nox_configuration.performance_measurement, "measure")

    with pytest.raises(RuntimeError, match="native builder arguments refused"):
        getattr(nox_configuration, session_name)(session)

    message = session.error.call_args.args[0]
    assert "output directory" in message
    assert "--basetemp=<path>" in message
    build.assert_not_called()
    accept.assert_not_called()
    measure.assert_not_called()
