"""Contracts for the option grammar that the public commands share."""

from __future__ import annotations

from typing import TYPE_CHECKING

from openai_responses_proxy.cli import application
from tests.cli.fixtures import invoke

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class OptionGrammarContracts:
    """Keep every option value inside its grammar before a command runs."""

    def test_ports_and_deadlines_are_rejected_at_the_command_boundary(
        self, *, mocker: MockerFixture
    ) -> None:
        # A value that passed the grammar would run the command on this host.
        execute = mocker.patch.object(application, "_execute", return_value=0)
        digits = "Invalid value for --port: a port is a whole number written in decimal digits"
        too_large = "Invalid value for --port: a port is at most 65535"
        cases = (
            (("status", "--port", "0"), 'Invalid value "0" for --port. Must be >= 1.'),
            (("status", "--port", "65536"), 'Invalid value "65536" for --port. Must be <= 65535.'),
            # A decimal that overflows a float reached the conversion as an unhandled
            # OverflowError until Cyclopts 5.4.2: a traceback and exit status 1.
            (("status", "--port", "1.0e999"), digits),
            (("status", "--port", "-1.5e400"), digits),
            (("status", "--port="), digits),
            # A long digit string met the interpreter's integer-conversion limit.
            (("status", "--port", "9" * 5000), too_large),
            (("status", "--port", "100000"), too_large),
            # A port is written in ASCII decimal digits. Each of these was accepted, and
            # a fraction and a base prefix ran on another port: 8.5 as 8, 9.5 as 10,
            # 0x50 as 80.
            (("status", "--port", "8.5"), digits),
            (("status", "--port", "9.5"), digits),
            (("status", "--port", "8080.0"), digits),
            (("status", "--port", "0x50"), digits),
            (("status", "--port", "8_080"), digits),
            (("status", "--port", "+8080"), digits),
            (("status", "--port", "\uff18\uff10\uff18\uff10"), digits),
            (("uninstall", "--port", "8.5"), digits),
            (
                ("reload", "--timeout-seconds", "0"),
                'Invalid value "0.0" for --timeout-seconds. Must be > 0.',
            ),
            (
                ("reload", "--timeout-seconds", "-1"),
                'Invalid value "-1.0" for --timeout-seconds. Must be > 0.',
            ),
            (
                ("reload", "--timeout-seconds", "nan"),
                'Invalid value "nan" for --timeout-seconds. Must be <= 3600.',
            ),
            # A deadline has an end: these were accepted without an upper bound.
            (
                ("reload", "--timeout-seconds", "inf"),
                'Invalid value "inf" for --timeout-seconds. Must be <= 3600.',
            ),
            (
                ("reload", "--timeout-seconds", "1e999"),
                'Invalid value "inf" for --timeout-seconds. Must be <= 3600.',
            ),
            (
                ("reload", "--timeout-seconds", "1e308"),
                'Invalid value "1e+308" for --timeout-seconds. Must be <= 3600.',
            ),
            (
                ("reload", "--timeout-seconds", "3600.5"),
                'Invalid value "3600.5" for --timeout-seconds. Must be <= 3600.',
            ),
            (
                ("rollback", "--to-release", "1.0.0", "--timeout-seconds", "inf"),
                'Invalid value "inf" for --timeout-seconds. Must be <= 3600.',
            ),
        )
        for arguments, problem in cases:
            code, stdout, stderr = invoke(*arguments)
            assert code == 2
            assert stdout == ""
            assert stderr == (
                "OpenAI Responses Proxy  Action required\n"
                "----------------------------------------\n"
                "\n"
                f"  Problem     {problem}\n"
                "\n"
                "Next\n"
                f"  openai-responses-proxy {arguments[0]} --help\n"
            )
        execute.assert_not_called()

    def test_ports_and_deadlines_inside_the_grammar_reach_the_command(
        self, *, mocker: MockerFixture
    ) -> None:
        execute = mocker.patch.object(application, "_execute", return_value=0)

        assert invoke("status", "--port", "08080")[0] == 0
        assert execute.call_args.kwargs["port"] == 8080
        assert invoke("status", "--port=65535")[0] == 0
        assert execute.call_args.kwargs["port"] == 65535
        assert invoke("status", "--port", "0" * 5000 + "80")[0] == 0
        assert execute.call_args.kwargs["port"] == 80
        assert invoke("reload", "--timeout-seconds", "3600")[0] == 0
        assert execute.call_args.kwargs["timeout_seconds"] == 3600.0
        assert invoke("reload", "--timeout-seconds", "0.5")[0] == 0
        assert execute.call_args.kwargs["timeout_seconds"] == 0.5
