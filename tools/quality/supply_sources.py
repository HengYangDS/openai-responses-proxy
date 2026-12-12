"""Read the publishers and registries that a supply reading names.

Every read here crosses the network or a guest: PyPI, npm, GitHub through `gh`, the Node and Python
indexes, the Docker Hub and GHCR registries, and the Parallels guest that runs the GitLab macOS job.
`tools.quality.supply` owns what is declared and what is due; this module only answers when each
release was published and what a tag resolves to now.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import cast

# A release tag carries at most a "v" or lychee's "lychee-v" prefix; anything else is another
# product's tag in a shared repository.
_TAG = re.compile(r"^(?:v|lychee-v)?(\d+(?:\.\d+)*)$")
# Mise's plain names resolve to their own registry; its aqua: and github: name a repository.
GITHUB_TOOLS = {
    "cue": "cue-lang/cue",
    "aqua:tamasfe/taplo": "tamasfe/taplo",
    "github:gitleaks/gitleaks": "gitleaks/gitleaks",
    "github:rhysd/actionlint": "rhysd/actionlint",
    "aqua:koalaman/shellcheck": "koalaman/shellcheck",
    "github:lycheeverse/lychee": "lycheeverse/lychee",
    "github:HengYangDS/ethos": "HengYangDS/ethos",
}
# The GitLab macOS job runs outside the Mise image, with the guest's own Mise, whose release the
# image's floor may not exceed.
GUEST = "CI macOS ARM64"
IMAGE_PINS = (
    (r"python:([\d.]+-bookworm)@sha256:([0-9a-f]{64})", "hub", "library/python"),
    (r"ghcr\.io/jdx/mise:([\d.]+-debian)@sha256:([0-9a-f]{64})", "ghcr", "jdx/mise"),
    (
        r"ghcr\.io/astral-sh/uv:([\d.]+-python[\d.]+-trixie-slim)@sha256:([0-9a-f]{64})",
        "ghcr",
        "astral-sh/uv",
    ),
    (
        r"ghcr\.io/renovatebot/renovate:([\d.]+)@sha256:([0-9a-f]{64})",
        "ghcr",
        "renovatebot/renovate",
    ),
)


def when(text: str) -> dt.datetime:
    """A published time as an aware datetime; Python reads the trailing Z since 3.11."""
    return dt.datetime.fromisoformat(text)


def _tool(name: str) -> str:
    """The absolute path of a tool this machine provides, or its bare name when it does not."""
    return shutil.which(name) or name


def _fetch(url: str) -> object:
    request = urllib.request.Request(url, headers={"User-Agent": "supply-reading/3"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def _pypi(name: str) -> dict[str, dt.datetime]:
    data = _fetch(f"https://pypi.org/pypi/{name}/json")
    if not isinstance(data, dict):
        return {}
    releases = cast("dict[str, list[dict[str, str]]]", data.get("releases", {}))
    return {
        version: min(when(item["upload_time_iso_8601"]) for item in files)
        for version, files in releases.items()
        if files and not all(item.get("yanked") for item in files)
    }


def _npm(name: str) -> dict[str, dt.datetime]:
    data = _fetch(f"https://registry.npmjs.org/{name.replace('/', '%2F')}")
    if not isinstance(data, dict):
        return {}
    times = cast("dict[str, str]", data.get("time", {}))
    versions = data.get("versions", {})
    return {
        version: when(at)
        for version, at in times.items()
        if isinstance(versions, dict) and version in versions
    }


def _github(repository: str) -> dict[str, dt.datetime]:
    completed = subprocess.run(
        [_tool("gh"), "api", f"repos/{repository}/releases?per_page=40"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        stdin=subprocess.DEVNULL,
        timeout=30,
        env={**os.environ, "GH_PROMPT_DISABLED": "1"},
    )
    found: dict[str, dt.datetime] = {}
    for item in json.loads(completed.stdout or "[]"):
        if item["draft"] or item["prerelease"] or not item["published_at"]:
            continue
        tag = _TAG.match(item["tag_name"].strip())
        if tag:
            found[tag.group(1)] = when(item["published_at"])
    return found


def _node_index(line: str) -> dict[str, dt.datetime]:
    index = _fetch("https://nodejs.org/dist/index.json")
    if not isinstance(index, list):
        return {}
    return {
        item["version"].lstrip("v"): dt.datetime.fromisoformat(item["date"]).replace(tzinfo=dt.UTC)
        for item in index
        if item["version"].lstrip("v").split(".")[0] == line
    }


def _python_index(series: str) -> dict[str, dt.datetime]:
    data = _fetch(
        "https://www.python.org/api/v2/downloads/release/?is_published=true&pre_release=false"
    )
    if not isinstance(data, list):
        return {}
    prefix = f"Python {series}."
    return {
        item["name"].removeprefix("Python "): when(item["release_date"])
        for item in data
        if item["name"].startswith(prefix)
    }


def guest_mise() -> tuple[str, str]:
    """The Mise of the guest that runs the GitLab macOS job, and why it could not be read."""
    try:
        listing = subprocess.run(
            [_tool("prlctl"), "list", "-a"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            stdin=subprocess.DEVNULL,
        )
        uuid = ""
        for line in listing.stdout.splitlines():
            fields = line.split()
            if fields and GUEST in line:
                uuid = fields[0]
        if not uuid:
            return "", f"guest {GUEST!r} not found"
        result = subprocess.run(
            [_tool("prlctl"), "exec", uuid, "/opt/homebrew/bin/mise --version"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
            stdin=subprocess.DEVNULL,
        )
        match = re.search(r"(\d+\.\d+\.\d+) macos", result.stdout or "")
        if match:
            return str(match[1]), ""
        return "", (result.stdout or result.stderr or "unreadable").strip()[:160]
    except (OSError, subprocess.SubprocessError) as error:
        return "", str(error)[:160]


def _registry_digest(kind: str, repository: str, tag: str) -> str | None:
    """The digest a tag resolves to now; a same-tag rebuild changes it without a version bump."""
    if kind == "hub":
        scope = f"repository:{repository}:pull"
        token = _fetch(f"https://auth.docker.io/token?service=registry.docker.io&scope={scope}")
        host = "https://registry-1.docker.io"
    else:
        token = _fetch(f"https://ghcr.io/token?scope=repository:{repository}:pull")
        host = "https://ghcr.io"
    if not isinstance(token, dict):
        return None
    request = urllib.request.Request(
        f"{host}/v2/{repository}/manifests/{tag}",
        headers={
            "Authorization": f"Bearer {token.get('token', '')}",
            "Accept": (
                "application/vnd.oci.image.index.v1+json, "
                "application/vnd.docker.distribution.manifest.list.v2+json"
            ),
        },
        method="HEAD",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        digest = str(response.headers.get("Docker-Content-Digest", ""))
    if not digest.startswith("sha256:"):
        return None
    return str(digest.split(":", 1)[1])


def digest_rows(root: Path, paths: tuple[str, ...]) -> list[dict[str, object]]:
    """One row per pinned image digest in `paths`, with the digest its tag resolves to now."""
    rows: list[dict[str, object]] = []
    seen: set[tuple[str, str, str]] = set()
    for path in paths:
        text = (root / path).read_text(encoding="utf-8")
        for pattern, kind, repository in IMAGE_PINS:
            for match in re.finditer(pattern, text):
                tag, pinned = match.group(1), match.group(2)
                if (repository, tag, pinned) in seen:
                    continue
                seen.add((repository, tag, pinned))
                try:
                    current = _registry_digest(kind, repository, tag)
                except OSError as error:  # a registry read failure is a row, not a stop
                    current, note = None, str(error)[:160]
                else:
                    note = ""
                rows.append(
                    {
                        "pin": f"{repository}:{tag} (digest)",
                        "source": "image digest",
                        "digest_pinned": pinned,
                        "digest_current": current,
                        "move": bool(current and current != pinned),
                        "held": False,
                        "error": note,
                    }
                )
    return rows


def lock_rows(root: Path) -> list[dict[str, object]]:
    """Refresh both locks at the release age on copies, and report what would move."""
    rows: list[dict[str, object]] = []
    if (root / "uv.lock").is_file():
        completed = subprocess.run(
            [_tool("mise"), "exec", "--locked", "--", "uv", "lock", "--upgrade", "--dry-run"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=180,
        )
        text = completed.stdout + completed.stderr
        moves = re.findall(r"^(?:Update|Add|Remove) .+$", text, flags=re.MULTILINE)
        rows.append(
            {
                "pin": "uv.lock",
                "source": "uv lock --upgrade --dry-run under its own age",
                "lock_moves": moves,
                "move": bool(moves),
                "held": False,
                "error": "" if completed.returncode == 0 else text[-300:],
            }
        )
    if (root / "package-lock.json").is_file():
        rows.append(_npm_lock_row(root))
    return rows


def _npm_lock_row(root: Path) -> dict[str, object]:
    # npm 12 reports `--dry-run` as up to date even when the update moves packages, so it runs on a
    # copy of both files.
    with tempfile.TemporaryDirectory(prefix="lock-refresh-") as prefix:
        for name in ("package.json", "package-lock.json"):
            (Path(prefix) / name).write_bytes((root / name).read_bytes())
        completed = subprocess.run(
            [
                _tool("mise"),
                "exec",
                "--locked",
                "--",
                "npm",
                "update",
                "--package-lock-only",
                "--ignore-scripts",
                "--prefix",
                prefix,
            ],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
            timeout=180,
        )

        def packages(path: Path) -> dict[str, str]:
            raw = json.loads(path.read_text(encoding="utf-8"))["packages"]
            return {
                "node_modules/" + item.split("node_modules/", 1)[1]: entry.get("version", "")
                for item, entry in raw.items()
                if "node_modules/" in item
            }

        before = packages(root / "package-lock.json")
        after = packages(Path(prefix) / "package-lock.json")
    moves = [
        f"{name.rsplit('node_modules/', 1)[-1]} {before.get(name, '')} -> {after.get(name, '')}"
        for name in sorted(set(before) | set(after))
        if before.get(name) != after.get(name)
    ]
    return {
        "pin": "package-lock.json",
        "source": "npm update --package-lock-only on a copy, its own age",
        "lock_moves": moves,
        "move": bool(moves),
        "held": False,
        "error": "" if completed.returncode == 0 else (completed.stdout + completed.stderr)[-300:],
    }


def releases(pin: str, version: str, source: str) -> dict[str, dt.datetime] | None:
    """Each published version of a pin and its publication time; None when no rule reads it."""
    if source.startswith("pyproject"):
        return _pypi(pin)
    if source == "package.json":
        return _npm(pin)
    if pin == "node":
        return _node_index(version.split(".", maxsplit=1)[0])
    if pin == "npm":
        return _npm("npm")
    if pin in {"python", "python-release-image"}:
        return _python_index(".".join(version.split(".")[:2]))
    if pin == "uv":
        return _pypi("uv")
    if pin in GITHUB_TOOLS.values() or source.startswith(("mise vars", "toolchains")):
        return _github(pin)
    return None
