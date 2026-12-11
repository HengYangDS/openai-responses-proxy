"""GitLab publication credential acquisition contracts."""

from __future__ import annotations

import io
import subprocess
import urllib.error
import urllib.request
from email.message import Message
from typing import TYPE_CHECKING

import pytest

from tools.release.publication.gitlab import publish

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


@pytest.mark.parametrize(
    ("kind", "authentication"),
    [
        (publish.CredentialKind.JOB_TOKEN, ("JOB-TOKEN", "token")),
        (publish.CredentialKind.PRIVATE_TOKEN, ("PRIVATE-TOKEN", "token")),
        (publish.CredentialKind.GLAB, ("Authorization", "Bearer token")),
    ],
)
def test_credential_kind_selects_one_exact_gitlab_authentication(
    kind: publish.CredentialKind, authentication: tuple[str, str]
) -> None:
    assert publish._authentication(kind, "token") == authentication


def _glab_status(
    stdout: str, returncode: int = 0, stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(("glab",), returncode, stdout=stdout, stderr=stderr)


@pytest.mark.parametrize(
    "token_line",
    [
        "  ✓ Token: glpat-example",
        "  ✓ Token found in operating system keyring: glpat-example",
    ],
    ids=["configuration", "keyring"],
)
def test_glab_login_reads_the_login_held_for_the_api_base_host(
    token_line: str, mocker: MockerFixture
) -> None:
    run = mocker.patch.object(
        publish.subprocess,
        "run",
        return_value=_glab_status(f"192.168.64.101:18086\n{token_line}\n  ✓ Token scopes: api\n"),
    )
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    assert publish.glab_login("http://192.168.64.101:18086/api/v4/") == "glpat-example"
    run.assert_called_once_with(
        ["/opt/glab", "auth", "status", "--hostname", "192.168.64.101:18086", "--show-token"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        stdin=subprocess.DEVNULL,
        timeout=publish.GLAB_STATUS_TIMEOUT_SECONDS,
    )


@pytest.mark.parametrize("stream", ["stdout", "stderr"], ids=["stdout", "stderr"])
def test_glab_login_reads_the_login_from_either_stream_glab_prints_it_on(
    stream: str, mocker: MockerFixture
) -> None:
    transcript = (
        "192.168.64.101:18086\n"
        "  \u2713 Logged in to 192.168.64.101:18086 as hengyang (keyring)\n"
        "  \u2713 Token found in operating system keyring: glpat-example.01.0y08m0dm3\n"
    )
    stdout, stderr = (transcript, "") if stream == "stdout" else ("", transcript)
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status(stdout, stderr=stderr))
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    assert publish.glab_login("http://192.168.64.101:18086/api/v4/") == "glpat-example.01.0y08m0dm3"


@pytest.mark.parametrize(
    ("returncode", "stdout"),
    [
        (1, ""),
        (0, "gitlab.example\n  ✓ Token scopes: api\n"),
        (0, "gitlab.example\n  ✓ Token: \n"),
        (0, "gitlab.example\n  ✓ Token: *****\n"),
        (0, "gitlab.example\n  ✓ Token found in a nameless place\n"),
    ],
    ids=["not-logged-in", "no-token-line", "empty-token", "masked-token", "storage-without-value"],
)
def test_glab_login_fails_closed_without_a_login(
    returncode: int, stdout: str, mocker: MockerFixture
) -> None:
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status(stdout, returncode))
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    with pytest.raises(publish.GitLabPublishError, match="glab auth login") as raised:
        publish.glab_login("https://gitlab.example/api/v4")

    assert "glpat" not in str(raised.value)


@pytest.mark.parametrize(
    "stderr",
    [
        "192.168.64.101:18086\n  \u2713 Token scopes: api\n",
        "192.168.64.101:18086\n  \u2713 Token: *****\n",
        "192.168.64.101:18086\n  \u2713 Token found in a nameless place\n",
    ],
    ids=["no-token-line", "masked-token", "storage-without-value"],
)
def test_glab_login_fails_closed_on_a_stderr_transcript_without_a_login(
    stderr: str, mocker: MockerFixture
) -> None:
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status("", stderr=stderr))
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    with pytest.raises(publish.GitLabPublishError, match="glab auth login"):
        publish.glab_login("https://gitlab.example/api/v4")


@pytest.mark.parametrize(
    ("api_base", "reason"),
    [
        ("not-a-url", "must be an HTTP"),
        ("https://:8080", "names no host"),
        ("https://gitlab.example/gitlab/api/v4", "private-token"),
    ],
)
def test_glab_login_requires_an_address_it_can_read(api_base: str, reason: str) -> None:
    with pytest.raises(publish.GitLabPublishError, match=reason):
        publish.glab_login(api_base)


@pytest.mark.parametrize(
    "failure",
    [OSError("boom"), subprocess.TimeoutExpired(("glab",), 30)],
    ids=["os-error", "timeout"],
)
def test_glab_login_reports_an_unusable_glab(failure: Exception, mocker: MockerFixture) -> None:
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")
    mocker.patch.object(publish.subprocess, "run", side_effect=failure)

    with pytest.raises(publish.GitLabPublishError, match="glab auth login"):
        publish.glab_login("https://gitlab.example/api/v4")


def test_glab_login_names_the_command_when_glab_is_unavailable(
    mocker: MockerFixture,
) -> None:
    mocker.patch.object(
        publish.hosted,
        "executable",
        side_effect=publish.GitLabPublishError("glab is unavailable"),
    )

    with pytest.raises(publish.GitLabPublishError, match="glab auth login") as raised:
        publish.glab_login("https://gitlab.example/api/v4")

    assert "unavailable" in str(raised.value)


def test_glab_login_keys_the_login_by_the_bare_host(mocker: MockerFixture) -> None:
    run = mocker.patch.object(
        publish.subprocess, "run", return_value=_glab_status("  ✓ Token: glpat-example\n")
    )
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    assert (
        publish.glab_login("https://oauth2:glpat-secret@GitLab.Example:8443/api/v4")
        == "glpat-example"
    )
    assert run.call_args.args[0][4] == "gitlab.example:8443"


@pytest.mark.parametrize(
    "api_base",
    ["https://oauth2:glpat-secret@gitlab.example/api/v4", "not-a-url"],
    ids=["userinfo", "no-host"],
)
def test_glab_login_never_prints_credentials_from_the_api_base(
    api_base: str, mocker: MockerFixture
) -> None:
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status("", 1))

    with pytest.raises(publish.GitLabPublishError) as raised:
        publish.glab_login(api_base)

    assert "glpat" not in str(raised.value)


def test_glab_login_rejects_an_invalid_port() -> None:
    with pytest.raises(publish.GitLabPublishError, match="invalid port"):
        publish.glab_login("https://gitlab.example:notaport/api/v4")


def test_glab_login_refuses_a_base_below_a_path_prefix() -> None:
    with pytest.raises(publish.GitLabPublishError, match="/gitlab"):
        publish.glab_login("https://gitlab.example/gitlab/api/v4")


@pytest.mark.parametrize(
    "token_line",
    [
        "  ✓ Token found in macOS keychain: glpat-example",
        "  ✓ Token found in file /Users/maintainer/.config/glab-cli/config.yml: glpat-example",
    ],
    ids=["other-keyring-name", "file-source"],
)
def test_glab_login_reads_the_login_from_any_source_glab_names(
    token_line: str, mocker: MockerFixture
) -> None:
    mocker.patch.object(
        publish.subprocess, "run", return_value=_glab_status(f"gitlab.example\n{token_line}\n")
    )
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    assert publish.glab_login("https://gitlab.example/api/v4") == "glpat-example"


def test_glab_login_refuses_the_real_environment_variable_transcript(
    mocker: MockerFixture,
) -> None:
    """The transcript glab 1.135.0 prints when a variable supplies its token."""
    stderr = (
        "192.168.64.101:18086\n"
        "  ! Token is from environment variable GITLAB_TOKEN. A wrapper may be injecting "
        "a different or expired token.\n"
        "  \u2713 Token found in environment variable GITLAB_TOKEN: glpat-injected\n"
    )
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status("", stderr=stderr))
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    with pytest.raises(publish.GitLabPublishError, match="GITLAB_TOKEN") as raised:
        publish.glab_login("https://gitlab.example/api/v4")

    assert "glpat" not in str(raised.value)
    assert "private-token" in str(raised.value)


def test_glab_login_refuses_a_login_glab_takes_from_the_environment(
    mocker: MockerFixture,
) -> None:
    stdout = (
        "gitlab.example\n"
        "  ✓ Token is from environment variable GITLAB_TOKEN. "
        "A wrapper may be injecting a different or expired token.\n"
    )
    mocker.patch.object(publish.subprocess, "run", return_value=_glab_status(stdout))
    mocker.patch.object(publish.hosted, "executable", return_value="/opt/glab")

    with pytest.raises(publish.GitLabPublishError, match="GITLAB_TOKEN") as raised:
        publish.glab_login("https://gitlab.example/api/v4")

    assert "private-token" in str(raised.value)


@pytest.mark.parametrize(
    ("kind", "header", "value"),
    [
        (publish.CredentialKind.JOB_TOKEN, "Job-token", "token"),
        (publish.CredentialKind.PRIVATE_TOKEN, "Private-token", "token"),
        (publish.CredentialKind.GLAB, "Authorization", "Bearer token"),
    ],
    ids=["job-token", "private-token", "glab"],
)
def test_request_sends_exactly_the_declared_kind_s_credential_header(
    kind: publish.CredentialKind, header: str, value: str, mocker: MockerFixture
) -> None:
    response = mocker.MagicMock()
    response.__enter__.return_value.read.return_value = b"payload"
    open_url = mocker.patch.object(publish.urllib.request, "urlopen", return_value=response)

    assert publish._request("https://gitlab.example/api", "token", kind) == b"payload"
    assert dict(open_url.call_args.args[0].header_items()) == {header: value}


def _rejected(
    kind: publish.CredentialKind, mocker: MockerFixture
) -> pytest.ExceptionInfo[publish.GitLabPublishError]:
    stream = io.BytesIO(b"401 Unauthorized")
    error = urllib.error.HTTPError(
        "https://gitlab.example/api", 401, "Unauthorized", Message(), stream
    )
    mocker.patch.object(publish.urllib.request, "urlopen", side_effect=error)
    with pytest.raises(publish.GitLabPublishError) as raised:
        publish._request("https://gitlab.example/api", "not-a-secret", kind)
    return raised


def test_a_rejected_glab_login_names_the_expired_login(mocker: MockerFixture) -> None:
    raised = _rejected(publish.CredentialKind.GLAB, mocker)

    assert "glab auth login" in str(raised.value)


def test_a_rejected_job_token_does_not_name_the_glab_login(mocker: MockerFixture) -> None:
    raised = _rejected(publish.CredentialKind.JOB_TOKEN, mocker)

    assert "glab auth login" not in str(raised.value)
