"""Publish one immutable GitLab-native release asset set."""

from __future__ import annotations

import contextlib
import json
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections.abc import Mapping
from enum import StrEnum
from http import HTTPStatus
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit

from openai_responses_proxy import product_identity
from tools.release import identity
from tools.release.artifact import assembly
from tools.release.publication import hosted
from tools.release.publication.gitlab import observe as gitlab_observer

# A provider error body is reported up to this many bytes.
_ERROR_DETAIL_BYTES = 2048


class GitLabPublishError(RuntimeError):
    """GitLab publication failed or conflicts with immutable identity."""


class _GitLabResourceMissingError(GitLabPublishError):
    """One exact GitLab publication resource does not exist."""


class CredentialKind(StrEnum):
    """GitLab credential semantics admitted by the publication adapter."""

    JOB_TOKEN = "job-token"
    PRIVATE_TOKEN = "private-token"
    GLAB = "glab"


class _GitLabAuthentication(NamedTuple):
    """The header one credential kind sends, and the prefix of its value."""

    header: str
    prefix: str


_AUTHENTICATION: Mapping[CredentialKind, _GitLabAuthentication] = {
    CredentialKind.JOB_TOKEN: _GitLabAuthentication("JOB-TOKEN", ""),
    CredentialKind.PRIVATE_TOKEN: _GitLabAuthentication("PRIVATE-TOKEN", ""),
    CredentialKind.GLAB: _GitLabAuthentication("Authorization", "Bearer "),
}

# The command that gives a host one GitLab login; it names glab's own surface.
GLAB_LOGIN_COMMAND = "glab auth login"
# glab answers one login query within this many seconds or the adapter fails closed.
GLAB_STATUS_TIMEOUT_SECONDS = 30
# glab names the source of the login it would use: a stored one under
# `Token found in <source>: <value>` or `Token: <value>`, or an environment
# variable that overrides it, which this kind does not read. glab 1.135.0 names
# that override twice, once as a `!` note and once as
# `✓ Token found in environment variable <NAME>: <value>`, so the stored-login
# prefix alone would accept the environment's token as a stored one.
_GLAB_STORED_TOKEN_PREFIX = "Token found in "
_GLAB_CONFIGURED_TOKEN_PREFIX = "Token: "
_GLAB_ENVIRONMENT_TOKEN_PREFIX = "Token is from environment variable "
_GLAB_ENVIRONMENT_STORED_PREFIX = "Token found in environment variable "
# glab marks a note with "!" where it marks a fact with "✓"; both carry a source.
_GLAB_LINE_MARKERS = ("✓ ", "! ")


def _authentication(kind: CredentialKind, token: str) -> tuple[str, str]:
    """Return the header one declared credential kind sends and its value."""
    entry = _AUTHENTICATION[kind]
    return entry.header, f"{entry.prefix}{token}"


def _api_host(api_base: str) -> str:
    """Return the host under which glab stores a login for one GitLab API base."""
    parts = urlsplit(api_base)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise GitLabPublishError("GitLab API base must be an HTTP(S) URL")
    if parts.hostname is None:
        raise GitLabPublishError("GitLab API base names no host")
    try:
        port = parts.port
    except ValueError as error:
        raise GitLabPublishError("GitLab API base names an invalid port") from error
    path = parts.path.rstrip("/").removesuffix("/api/v4")
    if path:
        raise GitLabPublishError(
            f"glab logins are keyed by host, and the GitLab API base names the "
            f"path prefix {path}; use the private-token kind for that instance"
        )
    return f"{parts.hostname}:{port}" if port is not None else parts.hostname


def _glab_environment_variable(text: str) -> str | None:
    """Return the variable glab says supplies its token, in either form it prints."""
    if text.startswith(_GLAB_ENVIRONMENT_STORED_PREFIX):
        return (
            text[len(_GLAB_ENVIRONMENT_STORED_PREFIX) :].split(":", 1)[0].strip()
            or "an unnamed variable"
        )
    if text.startswith(_GLAB_ENVIRONMENT_TOKEN_PREFIX):
        return (
            text[len(_GLAB_ENVIRONMENT_TOKEN_PREFIX) :].split(".", 1)[0].strip()
            or "an unnamed variable"
        )
    return None


def _glab_token(output: str) -> str:
    """Return the login glab printed, ignoring its status and scope lines.

    glab 1.135.0 writes the whole report to stderr and leaves stdout empty, so the
    caller passes both streams joined as one transcript; the parser does not care
    which stream a line came from.
    """
    for line in output.splitlines():
        text = line.strip()
        for marker in _GLAB_LINE_MARKERS:
            text = text.removeprefix(marker)
        variable = _glab_environment_variable(text)
        if variable is not None:
            raise GitLabPublishError(
                f"glab takes its token from the environment variable {variable}; "
                f"this kind reads only the login glab stores, so unset it or use "
                f"the private-token kind"
            )
        if text.startswith(_GLAB_STORED_TOKEN_PREFIX):
            _, separator, value = text.rpartition(": ")
            token = value.strip() if separator else ""
        elif text.startswith(_GLAB_CONFIGURED_TOKEN_PREFIX):
            token = text[len(_GLAB_CONFIGURED_TOKEN_PREFIX) :].strip()
        else:
            continue
        if token and set(token) != {"*"}:
            return token
    return ""


def glab_login(api_base: str) -> str:
    """Read the login glab holds for the host of one GitLab API base."""
    host = _api_host(api_base)
    try:
        glab = hosted.executable("glab", GitLabPublishError)
    except GitLabPublishError as error:
        raise GitLabPublishError(
            f"glab is unavailable, so no login for {host} can be read; "
            f"install glab and run `{GLAB_LOGIN_COMMAND}`"
        ) from error
    try:
        completed = subprocess.run(
            [glab, "auth", "status", "--hostname", host, "--show-token"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=GLAB_STATUS_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise GitLabPublishError(f"no glab login for {host}; run `{GLAB_LOGIN_COMMAND}`") from error
    # glab 1.135.0 prints its report on stderr while older releases used stdout.
    # Read the transcript it wrote, whichever stream carried it, and never merge
    # the two into a token: a line is either a login or not.
    transcript = "\n".join(part for part in (completed.stdout, completed.stderr) if part)
    token = _glab_token(transcript) if completed.returncode == 0 else ""
    if not token:
        raise GitLabPublishError(f"no glab login for {host}; run `{GLAB_LOGIN_COMMAND}`")
    return token


def _request(
    url: str,
    token: str,
    credential_kind: CredentialKind,
    *,
    data: bytes | None = None,
    method: str = "GET",
) -> bytes:
    request = urllib.request.Request(url, data=data, method=method)
    header, value = _authentication(credential_kind, token)
    request.add_header(header, value)
    if data is not None and method == "POST":
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request) as response:
            content: object = response.read()
            if not isinstance(content, bytes):
                raise GitLabPublishError("GitLab publication response is not binary")
            return content
    except urllib.error.HTTPError as error:
        try:
            detail = _error_detail(error)
            if error.code == HTTPStatus.NOT_FOUND:
                raise _GitLabResourceMissingError(f"GitLab resource is missing{detail}") from error
            if error.code == HTTPStatus.CONFLICT:
                raise FileExistsError(url) from error
            if error.code == HTTPStatus.UNAUTHORIZED and credential_kind is CredentialKind.GLAB:
                raise GitLabPublishError(
                    f"GitLab rejected the glab login for this host{detail}; "
                    f"it may have expired, run `{GLAB_LOGIN_COMMAND}`"
                ) from error
            raise GitLabPublishError(
                f"GitLab publication failed with HTTP {error.code}{detail}"
            ) from error
        finally:
            error.close()
    except (OSError, urllib.error.URLError) as error:
        raise GitLabPublishError("GitLab publication transport failed") from error


def _verify(assets: Path, trust: str, version: str) -> list[str]:
    """Verify one complete pre-signed bundle of the tag's version without changing its bytes."""
    try:
        return sorted(assembly.verify(assets, trust=trust, version=version))
    except (OSError, ValueError) as error:
        raise GitLabPublishError(f"release asset verification failed: {error}") from error


def preflight(
    *,
    api_base: str,
    project_id: int,
    tag: str,
    commit_oid: str,
    source: Path,
) -> str:
    """Refuse each unusable publication input by name and return the exact API root."""
    try:
        root = gitlab_observer.api_root(api_base)
    except ValueError as error:
        raise GitLabPublishError(str(error)) from error
    if not identity.is_tag(tag):
        raise GitLabPublishError(f"GitLab release tag is not a release tag: {tag!r}")
    if len(commit_oid) not in {40, 64}:
        raise GitLabPublishError("GitLab release commit must be a full object id")
    if project_id < 1:
        raise GitLabPublishError("GitLab project id must be positive")
    if not source.is_dir() or source.is_symlink():
        raise GitLabPublishError(f"GitLab release asset directory is invalid: {source}")
    return root


def publish(
    *,
    api_base: str,
    project_id: int,
    tag: str,
    commit_oid: str,
    token: str,
    credential_kind: CredentialKind,
    source: Path,
    trust: str,
) -> str:
    """Upload, re-download, verify, then create or validate one GitLab Release."""
    api_base = preflight(
        api_base=api_base, project_id=project_id, tag=tag, commit_oid=commit_oid, source=source
    )
    with tempfile.TemporaryDirectory(
        prefix=f"{product_identity.PRODUCT_SLUG}-gitlab-release-"
    ) as name:
        root, downloaded = Path(name) / "assets", Path(name) / "downloaded"
        shutil.copytree(source, root)
        downloaded.mkdir()
        version = identity.version_from_tag(tag)
        names = _verify(root, trust, version)
        _verify_tag_pipeline(
            api_base=api_base,
            project_id=project_id,
            tag=tag,
            commit_oid=commit_oid,
            token=token,
            credential_kind=credential_kind,
        )
        asset_base = (
            f"{api_base.rstrip('/')}/projects/{project_id}/packages/generic/"
            f"{product_identity.PRODUCT_SLUG}/{tag}"
        )
        links = [
            {"name": item, "url": f"{asset_base}/{item}", "link_type": "package"} for item in names
        ]
        release = {
            "tag_name": tag,
            "name": product_identity.release_title(tag),
            "description": (
                "Provider-native source release. See CHANGELOG.md for user-relevant changes."
            ),
            "assets": {"links": links},
        }
        endpoint = f"{api_base.rstrip('/')}/projects/{project_id}/releases"
        try:
            existing = json.loads(_request(f"{endpoint}/{tag}", token, credential_kind))
        except _GitLabResourceMissingError:
            existing = None
        else:
            _require_matching_release(existing, release, links)
        for asset_name in names:
            payload = (root / asset_name).read_bytes()
            try:
                received = _request(f"{asset_base}/{asset_name}", token, credential_kind)
            except _GitLabResourceMissingError:
                with contextlib.suppress(FileExistsError):
                    _request(
                        f"{asset_base}/{asset_name}",
                        token,
                        credential_kind,
                        data=payload,
                        method="PUT",
                    )
                received = _request(f"{asset_base}/{asset_name}", token, credential_kind)
            if received != payload:
                raise GitLabPublishError(
                    f"GitLab release asset differs before upload: {asset_name}"
                )
            (downloaded / asset_name).write_bytes(received)
        if _verify(downloaded, trust, version) != names:
            raise GitLabPublishError("GitLab release asset inventory differs after upload")
        result = "matched"
        if existing is None:
            try:
                _request(
                    endpoint,
                    token,
                    credential_kind,
                    data=json.dumps(release).encode(),
                    method="POST",
                )
                result = "created"
            except FileExistsError:
                pass
        persisted = json.loads(_request(f"{endpoint}/{tag}", token, credential_kind))
        _require_matching_release(persisted, release, links)
        return result


def _verify_tag_pipeline(
    *,
    api_base: str,
    project_id: int,
    tag: str,
    commit_oid: str,
    token: str,
    credential_kind: CredentialKind,
) -> None:
    """Require GitLab's own tag pipeline to have passed on the release commit before any write."""

    def read_object(url: str) -> object:
        try:
            return json.loads(_request(url, token, credential_kind))
        except json.JSONDecodeError as error:
            raise gitlab_observer.GitLabProofError("GitLab CI evidence is malformed") from error
        except _GitLabResourceMissingError as error:
            raise gitlab_observer.GitLabProofError("GitLab tag or pipeline is missing") from error

    def read_items(url: str) -> list[object]:
        value = read_object(url)
        if not isinstance(value, list):
            raise gitlab_observer.GitLabProofError("GitLab CI evidence is malformed")
        return list[object](value)

    try:
        gitlab_observer.tag_pipeline(
            api_base=api_base,
            project=str(project_id),
            tag=tag,
            commit_oid=commit_oid,
            read_object=read_object,
            read_items=read_items,
        )
    except gitlab_observer.GitLabProofError as error:
        raise GitLabPublishError(f"GitLab tag pipeline has not passed: {error}") from error


def _require_matching_release(
    existing: object, expected: Mapping[str, object], expected_links: list[dict[str, str]]
) -> None:
    """Require one existing Release to equal the requested immutable identity."""
    if not isinstance(existing, Mapping):
        raise GitLabPublishError("existing GitLab release does not match immutable identity")
    assets = existing.get("assets")
    links = assets.get("links") if isinstance(assets, Mapping) else None
    observed_links: list[dict[str, str]] = []
    if isinstance(links, list):
        for link in links:
            match link:
                case {"name": str(name), "url": str(url), "link_type": str(link_type)}:
                    observed_links.append({"name": name, "url": url, "link_type": link_type})
                case _:
                    raise GitLabPublishError(
                        "existing GitLab release does not match immutable identity"
                    )
    if (
        existing.get("tag_name") != expected["tag_name"]
        or existing.get("name") != expected["name"]
        or existing.get("description") != expected["description"]
        or sorted(observed_links, key=lambda link: link["name"]) != expected_links
    ):
        raise GitLabPublishError("existing GitLab release does not match immutable identity")


def _error_detail(error: urllib.error.HTTPError) -> str:
    """Return one bounded, credential-free provider diagnostic."""
    try:
        raw = error.read(_ERROR_DETAIL_BYTES + 1)
    except OSError:
        return ""
    if len(raw) > _ERROR_DETAIL_BYTES:
        raw = raw[:_ERROR_DETAIL_BYTES]
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        return ""
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        detail = text
    else:
        message = payload.get("message") if isinstance(payload, dict) else payload
        detail = message if isinstance(message, str) else json.dumps(message, sort_keys=True)
    return f": {detail[:512]}" if detail else ""
