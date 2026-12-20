"""Portable runtime roots, settings and validation contracts."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

import pytest

from openai_responses_proxy.runtime import config as runtime_config

if TYPE_CHECKING:
    from collections.abc import Mapping

    from pytest_mock import MockerFixture


class TestRuntimeConfiguration:
    def test_home_dir_expands_the_runtime_user_home(self, *, mocker: MockerFixture) -> None:
        mocker.patch.object(runtime_config.os.path, "expanduser", return_value="/portable/home")
        assert runtime_config.home_dir() == "/portable/home"

    def test_product_roots_are_portable_and_explicitly_overridable(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        cases = (
            (
                {"OPENAI_RESPONSES_PROXY_HOME": "~/payload"},
                "linux",
                ("payload", ".local/state/openai-responses-proxy"),
            ),
            (
                {"OPENAI_RESPONSES_PROXY_STATE_HOME": "~/state"},
                "darwin",
                ("Library/Application Support/openai-responses-proxy", "state"),
            ),
            (
                {
                    "XDG_DATA_HOME": "/portable/data",
                    "XDG_STATE_HOME": "/portable/state",
                },
                "linux",
                (
                    "/portable/data/openai-responses-proxy",
                    "/portable/state/openai-responses-proxy",
                ),
            ),
        )
        for environment, platform, expected in cases:
            mocker.patch.dict(runtime_config.os.environ, environment, clear=True)
            mocker.patch.object(runtime_config.sys, "platform", platform)
            mocker.patch.object(runtime_config, "home_dir", return_value="/home/tester")
            with subtests.test(platform=platform):
                assert runtime_config.data_dir().endswith(expected[0])
                assert runtime_config.state_dir().endswith(expected[1])

    def test_macos_state_root_is_not_lost_in_platform_matrix(
        self, *, mocker: MockerFixture
    ) -> None:
        """Keep the native macOS path branch covered on every CI host."""
        mocker.patch.dict(runtime_config.os.environ, {}, clear=True)
        mocker.patch.object(runtime_config.sys, "platform", "darwin")
        mocker.patch.object(runtime_config, "home_dir", return_value="/portable/user")

        assert runtime_config.state_dir() == "/portable/user/Library/Logs/openai-responses-proxy"

    def test_runtime_configuration_is_loopback_only_and_rejects_invalid_ports(
        self, subtests: pytest.Subtests
    ) -> None:
        assert runtime_config.listener_host() == "127.0.0.1"
        for value in ("0", "65536", "not-a-port"):
            with (
                subtests.test(value=value),
                pytest.raises(runtime_config.ConfigurationError),
            ):
                runtime_config.listener_port({runtime_config.PROXY_PORT_ENV: value})

    def test_runtime_log_defaults_share_the_portable_state_owner(
        self, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.dict(runtime_config.os.environ, {}, clear=True)
        mocker.patch.object(runtime_config, "state_dir", return_value="/portable/state")
        assert runtime_config.proxy_log_path() == "/portable/state/proxy.log"
        assert runtime_config.watchdog_log_path() == "/portable/state/watchdog.log"

    def test_relative_or_empty_xdg_and_log_overrides_fall_back_to_defaults(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        mocker.patch.object(runtime_config.sys, "platform", "linux")
        mocker.patch.object(runtime_config, "home_dir", return_value="/home/tester")
        data_root = "/home/tester/.local/share/openai-responses-proxy"
        state_root = "/home/tester/.local/state/openai-responses-proxy"
        for value in ("relative/data", ""):
            environment = {"XDG_DATA_HOME": value, "XDG_STATE_HOME": value}
            with subtests.test(xdg=value):
                assert runtime_config.data_dir(environment) == data_root
                assert runtime_config.state_dir(environment) == state_root
        for value in ("logs/proxy.log", ""):
            environment = {
                runtime_config.PROXY_LOG_ENV: value,
                runtime_config.WATCHDOG_LOG_ENV: value,
            }
            with subtests.test(log=value):
                assert runtime_config.proxy_log_path(environment) == f"{state_root}/proxy.log"
                assert runtime_config.watchdog_log_path(environment) == f"{state_root}/watchdog.log"
        assert (
            runtime_config.proxy_log_path({runtime_config.PROXY_LOG_ENV: "/absolute/proxy.log"})
            == "/absolute/proxy.log"
        )
        assert (
            runtime_config.watchdog_log_path(
                {runtime_config.WATCHDOG_LOG_ENV: "/absolute/watchdog.log"}
            )
            == "/absolute/watchdog.log"
        )

    def test_runtime_path_overrides_expand_against_the_supplied_home(self) -> None:
        environment = {
            "HOME": "/portable/home",
            runtime_config.HOME_ENV: "~/payload",
            runtime_config.STATE_HOME_ENV: "~/state",
        }
        assert runtime_config.data_dir(environment) == "/portable/home/payload"
        assert runtime_config.state_dir(environment) == "/portable/home/state"

    def test_root_overrides_read_a_backslash_as_a_filename_character(self) -> None:
        """POSIX paths: a tilde before a backslash names no home, and a backslash no separator."""
        environment = {
            "HOME": "/portable/home",
            runtime_config.HOME_ENV: "~\\payload",
            runtime_config.STATE_HOME_ENV: "~/state\\logs",
        }
        assert runtime_config.data_dir(environment) == str(Path.cwd() / "~\\payload")
        assert runtime_config.state_dir(environment) == "/portable/home/state\\logs"

    def test_runtime_settings_expose_only_the_owned_configuration_model(self) -> None:
        assert set(runtime_config.Settings.__dataclass_fields__) == {
            "host",
            "port",
            "proxy_log",
            "watchdog_log",
            "upstream_timeout",
            "upstream_read_timeout",
            "catalog_timeout",
            "catalog_max_bytes",
            "request_body_max_bytes",
            "request_body_timeout",
            "sse_buffer_max_bytes",
            "watchdog_interval",
            "watchdog_max_backoff",
            "response_failed_compaction_budget",
            "response_failed_max_stages",
        }
        settings = runtime_config.load({})
        assert settings.listener == (
            runtime_config.listener_host(),
            runtime_config.DEFAULT_PORT,
        )

    def test_runtime_settings_have_one_owner_and_strict_validation(
        self, subtests: pytest.Subtests
    ) -> None:
        environment = {
            runtime_config.PROXY_PORT_ENV: "8801",
            runtime_config.PROXY_LOG_MAX_BYTES_ENV: "8192",
            runtime_config.PROXY_LOG_BACKUP_COUNT_ENV: "4",
            runtime_config.WATCHDOG_LOG_MAX_BYTES_ENV: "12288",
            runtime_config.WATCHDOG_LOG_BACKUP_COUNT_ENV: "5",
            runtime_config.UPSTREAM_TIMEOUT_ENV: "30",
            runtime_config.UPSTREAM_READ_TIMEOUT_ENV: "15.5",
            "OPENAI_RESPONSES_PROXY_REQUEST_BODY_MAX_BYTES": "16384",
            "OPENAI_RESPONSES_PROXY_REQUEST_BODY_TIMEOUT": "2.5",
            "OPENAI_RESPONSES_PROXY_SSE_BUFFER_MAX_BYTES": "16384",
            runtime_config.WATCHDOG_INTERVAL_ENV: "3",
            runtime_config.WATCHDOG_MAX_BACKOFF_ENV: "12",
            runtime_config.RESPONSE_FAILED_COMPACTION_BUDGET_ENV: "65536",
            runtime_config.RESPONSE_FAILED_MAX_STAGES_ENV: "2",
        }
        settings = runtime_config.load(environment)
        assert settings.listener == ("127.0.0.1", 8801)
        assert settings.proxy_log.max_bytes == 8192
        assert settings.proxy_log.backup_count == 4
        assert settings.watchdog_log.max_bytes == 12288
        assert settings.watchdog_log.backup_count == 5
        assert settings.upstream_timeout == 30
        assert settings.upstream_read_timeout == 15.5
        assert settings.request_body_max_bytes == 16384
        assert settings.request_body_timeout == 2.5
        assert settings.sse_buffer_max_bytes == 16384
        assert settings.watchdog_interval == 3
        assert settings.watchdog_max_backoff == 12
        assert settings.response_failed_compaction_budget == 65536
        assert settings.response_failed_max_stages == 2

        invalid = (
            (runtime_config.PROXY_PORT_ENV, True),
            (runtime_config.PROXY_LOG_MAX_BYTES_ENV, "4095"),
            (runtime_config.PROXY_LOG_BACKUP_COUNT_ENV, "11"),
            (runtime_config.UPSTREAM_TIMEOUT_ENV, "0"),
            (runtime_config.UPSTREAM_READ_TIMEOUT_ENV, "infinity"),
            ("OPENAI_RESPONSES_PROXY_REQUEST_BODY_MAX_BYTES", "4095"),
            ("OPENAI_RESPONSES_PROXY_REQUEST_BODY_MAX_BYTES", "268435457"),
            ("OPENAI_RESPONSES_PROXY_REQUEST_BODY_TIMEOUT", "0"),
            ("OPENAI_RESPONSES_PROXY_REQUEST_BODY_TIMEOUT", "nan"),
            ("OPENAI_RESPONSES_PROXY_SSE_BUFFER_MAX_BYTES", "4095"),
            ("OPENAI_RESPONSES_PROXY_SSE_BUFFER_MAX_BYTES", "268435457"),
            (runtime_config.WATCHDOG_INTERVAL_ENV, "-1"),
            (runtime_config.WATCHDOG_MAX_BACKOFF_ENV, "not-a-number"),
            (runtime_config.WATCHDOG_MAX_BACKOFF_ENV, False),
            (runtime_config.RESPONSE_FAILED_COMPACTION_BUDGET_ENV, "4095"),
            (runtime_config.RESPONSE_FAILED_MAX_STAGES_ENV, "9"),
        )
        for name, value in invalid:
            with (
                subtests.test(name=name, value=value),
                pytest.raises(runtime_config.ConfigurationError),
            ):
                runtime_config.load(cast("Mapping[str, str]", {name: value}))
