"""Persist one watchdog in the user's GUI login or Background launchd domain."""

from __future__ import annotations

import os
import plistlib
import posixpath
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast
from xml.parsers.expat import ExpatError

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import system_tools
from openai_responses_proxy.lifecycle.supervision import process
from openai_responses_proxy.serving import identity
from openai_responses_proxy.serving import inventory
from openai_responses_proxy.serving import roles as serving_roles

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Sequence

    from openai_responses_proxy.lifecycle import runtime_spec

_SERVICE_ABSENT = 113
_PID = re.compile(r"(?m)^\s*pid = (?P<pid>[1-9][0-9]*)\s*$")
_GUI_ASID = re.compile(r"(?m)^\tgui asid = [1-9][0-9]*\s*$")
_SESSION_TYPES = ("Aqua", "Background")


@dataclass(frozen=True, slots=True)
class _Service:
    registered: bool
    pid: int | None


_COMMAND_TIMEOUT_SECONDS = 30.0


def _run_text(command: list[str], step: str) -> subprocess.CompletedProcess[str]:
    """Run one bounded launchctl or plutil command, naming the step on expiry."""
    try:
        return subprocess.run(
            command,
            capture_output=True,
            check=False,
            text=True,
            encoding="locale",
            timeout=_COMMAND_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        raise errors.InstallError(f"{step} timed out") from error


def _native_tool(name: str) -> str:
    """Resolve one macOS system tool from trusted system directories, never the caller's PATH."""
    executable = system_tools.posix_tool(name)
    if executable is None:
        raise errors.InstallError(f"native macOS tool is unavailable: {name}")
    return executable


def _plist_path(ctx: runtime_spec.NativeServiceContext) -> str:
    """Return the launch-agent carrier owned by this service identity."""
    return str(Path(ctx.user_home, "Library", "LaunchAgents", f"{ctx.service_id}.plist"))


def _user_domain() -> str:
    getuid: object = getattr(os, "getuid", None)
    if not callable(getuid):
        raise errors.InstallError("macOS user identity is unavailable")
    uid = cast("Callable[[], int]", getuid)()
    return f"user/{uid}"


def _service_target(ctx: runtime_spec.NativeServiceContext, domain: str) -> str:
    return f"{domain}/{ctx.service_id}"


def _domains() -> tuple[str, ...]:
    """Prove the user domain; list its GUI login domain last when one exists."""
    domain = _user_domain()
    completed = _run_text(
        [_native_tool("launchctl"), "print", domain],
        "launchctl domain print",
    )
    if completed.returncode:
        raise errors.NativeServiceUnavailableError(
            "a reachable launchd user domain is required for macOS installation"
        )
    if (
        not completed.stdout.startswith(f"{domain} = {{\n")
        or "\ttype = user\n" not in completed.stdout
    ):
        raise errors.InstallError("launchd user-domain identity is unproved")
    if _GUI_ASID.search(completed.stdout):
        return domain, domain.replace("user/", "gui/", 1)
    return (domain,)


def _service(ctx: runtime_spec.NativeServiceContext, domain: str) -> _Service:
    completed = _run_text(
        [_native_tool("launchctl"), "print", _service_target(ctx, domain)],
        "launchctl service print",
    )
    if completed.returncode == _SERVICE_ABSENT:
        return _Service(registered=False, pid=None)
    if completed.returncode:
        msg = f"launchctl print failed (exit {completed.returncode})"
        raise errors.InstallError(msg)
    match = _PID.search(completed.stdout)
    return _Service(registered=True, pid=int(match.group("pid")) if match else None)


def _registered_service(
    ctx: runtime_spec.NativeServiceContext, domains: tuple[str, ...]
) -> tuple[str, _Service]:
    """Observe the applicable domains and reject competing registrations."""
    registered = [
        (domain, current) for domain in domains if (current := _service(ctx, domain)).registered
    ]
    if len(registered) > 1:
        raise errors.InstallError("launchd watchdog is registered in both user and GUI domains")
    return registered[0] if registered else (domains[0], _Service(registered=False, pid=None))


def _require_success(completed: subprocess.CompletedProcess[str], operation: str) -> None:
    if completed.returncode:
        msg = f"launchctl {operation} failed (exit {completed.returncode})"
        raise errors.InstallError(msg)


def render_plist(ctx: runtime_spec.NativeRuntimeContext) -> str:
    """Serialize the minimal launchd projection for one installed runtime."""
    payload = {
        "Label": ctx.service_id,
        "ProgramArguments": [ctx.executable, serving_roles.WATCHDOG_MODE],
        "LimitLoadToSessionType": list(_SESSION_TYPES),
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 5,
        "StandardOutPath": "/dev/null",
        "StandardErrorPath": posixpath.join(ctx.log_dir, "watchdog.stderr.log"),
        "EnvironmentVariables": {"HOME": ctx.user_home},
    }
    return plistlib.dumps(payload, fmt=plistlib.FMT_XML, sort_keys=False).decode()


def _carrier(ctx: runtime_spec.NativeServiceContext) -> tuple[bytes, str] | None:
    """Read only a regular launch agent bound to this home and installation."""
    home = Path(ctx.user_home)
    target = Path(_plist_path(ctx))
    relative = target.relative_to(home).as_posix()
    try:
        target.lstat()
    except FileNotFoundError:
        if (
            home.is_symlink()
            or (home.exists() and not home.is_dir())
            or any(
                parent.is_symlink() or (parent.exists() and not parent.is_dir())
                for parent in target.parents
                if parent.is_relative_to(home)
            )
        ):
            raise errors.InstallError("macOS launch-agent carrier ownership is unproved") from None
        return None
    except OSError as exc:
        raise errors.InstallError("macOS launch-agent carrier is unavailable") from exc
    target = owned_files.regular_file(home, relative, "macOS launch-agent carrier")
    try:
        content = target.read_bytes()
        payload = plistlib.loads(content)
    except (OSError, ValueError, TypeError, ExpatError, plistlib.InvalidFileException) as exc:
        raise errors.InstallError("macOS launch-agent carrier is invalid") from exc
    arguments = payload.get("ProgramArguments") if isinstance(payload, dict) else None
    environment = payload.get("EnvironmentVariables") if isinstance(payload, dict) else None
    if (
        not isinstance(payload, dict)
        or payload.get("Label") != ctx.service_id
        or not isinstance(arguments, list)
        or arguments[1:] != [serving_roles.WATCHDOG_MODE]
        or not all(isinstance(value, str) for value in arguments)
        or environment != {"HOME": ctx.user_home}
        or payload.get("LimitLoadToSessionType") != list(_SESSION_TYPES)
    ):
        raise errors.InstallError("macOS launch-agent carrier ownership is unproved")
    executable = str(arguments[0])
    path = Path(executable)
    resolved = path.resolve()
    root = Path(ctx.install_dir).resolve()
    if (
        not path.is_absolute()
        or not resolved.is_relative_to(root)
        or path.name != Path(inventory.EXECUTABLE).name
        or path.parent.name != "bin"
        or payload.get("Program", executable) != executable
    ):
        raise errors.InstallError("macOS launch-agent executable ownership is unproved")
    relative_path = resolved.relative_to(root)
    if (
        relative_path.parts[:1] != (identity.PAYLOAD_GENERATIONS_DIRNAME,)
        or Path(*relative_path.parts[2:]) != Path(inventory.EXECUTABLE)
        or not identity.is_payload_generation_name(relative_path.parts[1])
    ):
        raise errors.InstallError("macOS launch-agent executable ownership is unproved")
    return content, executable


def configured_executable(ctx: runtime_spec.NativeServiceContext) -> str | None:
    """Return the executable declared by this installation's valid carrier."""
    carrier = _carrier(ctx)
    return carrier[1] if carrier is not None else None


def projection_is_current(ctx: runtime_spec.NativeRuntimeContext) -> bool:
    """Return whether this installation's valid carrier is this release's rendering."""
    carrier = _carrier(ctx)
    return carrier is not None and carrier[0] == render_plist(ctx).encode()


def install(ctx: runtime_spec.NativeRuntimeContext) -> None:
    """Replace and prove one exact launchd watchdog process generation."""
    plist = _plist_path(ctx)
    previous_carrier = _carrier(ctx)
    previous_executable = previous_carrier[1] if previous_carrier is not None else None
    domains = _domains()
    previous_domain, previous = _registered_service(ctx, domains)
    # launchd reloads Aqua carriers at every GUI login but never restores a user-domain
    # registration after restart, so a GUI login's domain is preferred when one exists.
    target = domains[-1]
    generation = None
    if previous.pid is not None:
        if previous_executable is None:
            msg = "registered launchd watchdog executable is unproved"
            raise errors.InstallError(msg)
        generation = process.capture_executable(
            previous.pid,
            previous_executable,
            roles={serving_roles.WATCHDOG_MODE},
        )
        if generation is None:
            msg = "registered launchd watchdog process identity is unproved"
            raise errors.InstallError(msg)
    if previous.registered:
        bootout = _run_text(
            [_native_tool("launchctl"), "bootout", _service_target(ctx, previous_domain)],
            "launchctl bootout",
        )
        _require_success(bootout, "bootout")
    if generation is not None and not process.wait_for_exit(generation):
        msg = f"launchd watchdog generation {generation.pid} remains after bootout"
        raise errors.InstallError(msg)
    if previous.registered and _service(ctx, previous_domain).registered:
        raise errors.InstallError("launchd watchdog remains registered after bootout")
    if _carrier(ctx) != previous_carrier:
        raise errors.InstallError("macOS launch-agent carrier changed before replacement")

    try:
        Path(ctx.log_dir).mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError as exc:
        raise errors.InstallError(
            f"macOS launch-agent log directory is unavailable{errors.os_error_detail(exc)}"
        ) from exc
    owned_files.write_bytes(Path(plist), render_plist(ctx).encode(), root=Path(ctx.user_home))
    try:
        linted = subprocess.run(
            [_native_tool("plutil"), "-lint", plist],
            check=False,
            stdout=subprocess.DEVNULL,
            timeout=_COMMAND_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise errors.InstallError("plutil -lint timed out") from None
    if linted.returncode != 0:
        raise errors.InstallError(f"plutil -lint failed (exit {linted.returncode})")
    bootstrap = _run_text(
        [_native_tool("launchctl"), "bootstrap", target, plist],
        "launchctl bootstrap",
    )
    _require_success(bootstrap, "bootstrap")
    kickstart = _run_text(
        [_native_tool("launchctl"), "kickstart", "-p", _service_target(ctx, target)],
        "launchctl kickstart",
    )
    _require_success(kickstart, "kickstart")
    try:
        successor_pid = int(kickstart.stdout.strip())
    except ValueError as error:
        msg = "launchctl kickstart returned no watchdog pid"
        raise errors.InstallError(msg) from error
    observed = _service(ctx, target)
    if observed.pid != successor_pid:
        msg = "launchd watchdog pid was not re-observed for the exact service"
        raise errors.InstallError(msg)
    if previous.pid is not None and successor_pid == previous.pid:
        msg = "launchd watchdog generation did not change"
        raise errors.InstallError(msg)
    successor = process.wait_for_executable(
        successor_pid,
        ctx.executable,
        roles={serving_roles.WATCHDOG_MODE},
    )
    if successor is None or not process.owned_process_alive(successor):
        msg = "launchd successor watchdog process identity is unproved"
        raise errors.InstallError(msg)


def uninstall(ctx: runtime_spec.NativeServiceContext, _executables: Sequence[str]) -> None:
    """Boot out and remove only this installation's launchd service.

    launchd names the watchdog that it started and the carrier names its program, so the
    executables of the store's generations are not consulted.
    """
    plist = _plist_path(ctx)
    previous_carrier = _carrier(ctx)
    domain, current = _registered_service(ctx, _domains())
    generation = None
    if current.pid is not None:
        executable = previous_carrier[1] if previous_carrier is not None else None
        if executable is None:
            msg = "registered launchd watchdog executable is unproved"
            raise errors.InstallError(msg)
        generation = process.wait_for_executable(
            current.pid,
            executable,
            roles={serving_roles.WATCHDOG_MODE},
        )
        if generation is None:
            msg = "registered launchd watchdog process identity is unproved"
            raise errors.InstallError(msg)
    if current.registered:
        bootout = _run_text(
            [_native_tool("launchctl"), "bootout", _service_target(ctx, domain)],
            "launchctl bootout",
        )
        _require_success(bootout, "bootout")
    if generation is not None and not process.wait_for_exit(generation):
        msg = f"launchd watchdog generation {generation.pid} remains after bootout"
        raise errors.InstallError(msg)
    if _service(ctx, domain).registered:
        msg = "launchd watchdog remains registered after bootout"
        raise errors.InstallError(msg)
    if _carrier(ctx) != previous_carrier:
        raise errors.InstallError("macOS launch-agent carrier changed before removal")
    Path(plist).unlink(missing_ok=True)


def status(ctx: runtime_spec.NativeServiceContext) -> str:
    """Return the macOS launchd service's read-only status classification."""
    carrier = _carrier(ctx)
    _domain, current = _registered_service(ctx, _domains())
    if current.pid is not None:
        return "running"
    return "installed" if current.registered or carrier is not None else "absent"
