"""Publish immutable releases and observe their exact hosted identity."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Annotated
from typing import cast

from cyclopts import App
from cyclopts import Parameter

from openai_responses_proxy import json_value
from openai_responses_proxy import product_identity
from openai_responses_proxy.cli import presentation
from openai_responses_proxy.lifecycle.records import is_version
from tools.release import identity
from tools.release.publication import verification
from tools.release.publication.github import observe as github_observer
from tools.release.publication.github import publish as github

if TYPE_CHECKING:
    from collections.abc import Mapping


class PublicationError(RuntimeError):
    """One or more selected Forge publications did not complete."""


def _github(
    *,
    repository: str,
    tag: str,
    commit_oid: str,
    assets: Path,
    workspace: Path,
    checkout: Path | None = None,
) -> None:
    """Publish or verify one exact GitHub release."""
    state = github.publish(
        repository=repository,
        tag=tag,
        commit_oid=commit_oid,
        checkout=checkout or Path.cwd(),
        tag_trust=os.environ.get(product_identity.environment_name("GITHUB_TAG_TRUST"), ""),
        asset_trust=os.environ.get("RELEASE_ASSET_TRUST", ""),
        source=assets,
        workspace=workspace,
    )
    presentation.emit_line(f"GitHub release {state}: {tag}")


def _bundle(*, repository: str, tag: str, commit_oid: str, output: Path) -> None:
    """Place the verified signed bundle of the tag's passed GitHub Verify run in a new directory."""
    digests = github_observer.acquire_bundle(
        repository=repository,
        tag=tag,
        commit_oid=commit_oid,
        trust=os.environ.get("RELEASE_ASSET_TRUST", ""),
        output=output,
    )
    presentation.emit_line(f"release bundle verified: {len(digests)} files in {output}")


def _verify(
    *,
    tag: str,
    git_url: str,
    repository: str,
    anchor: Path,
    as_json: Annotated[bool, Parameter(name="--json", negative=False)] = False,
) -> None:
    """Verify one published tag without mutating the declared peer."""
    try:
        result = verification.verify(
            tag=tag,
            git_url=git_url,
            repository=repository,
            anchor=anchor,
        )
    except verification.PublicationError as error:
        result = {
            "schema_version": 2,
            "tag": tag,
            "verified": False,
            "reasons": list(error.reasons),
            "forges": {},
        }
    if as_json:
        presentation.emit_document(cast("Mapping[str, object]", json_value.thaw_value(result)))
    else:
        verdict = "VERIFIED" if result["verified"] else "UNVERIFIED"
        presentation.emit_line(f"publication proof: {verdict}")
    if not result["verified"]:
        raise SystemExit(1)


def _predecessor(
    *,
    repository: str,
    github_environment: Path,
    candidate_version: str | None = None,
    candidate_tag: str | None = None,
    candidate_source: Path | None = None,
) -> None:
    """Print the exact published predecessor for one candidate identity."""
    if (
        sum(value is not None for value in (candidate_version, candidate_tag, candidate_source))
        != 1
    ):
        raise ValueError("provide exactly one candidate version, tag or source")
    if candidate_source is not None:
        try:
            candidate_version = (candidate_source / "VERSION").read_text(encoding="utf-8").strip()
        except OSError as error:
            raise ValueError("candidate source VERSION is unavailable") from error
        if not is_version(candidate_version):
            raise ValueError("candidate source VERSION is not a release SemVer")
    version = (
        candidate_version
        if candidate_version is not None
        else identity.version_from_tag(candidate_tag or "")
    )
    tag = github_observer.published_predecessor(repository=repository, version=version)
    with github_environment.open("a", encoding="utf-8", newline="\n") as environment:
        environment.write(f"{product_identity.environment_name('PREVIOUS_RELEASE_TAG')}={tag}\n")
    presentation.emit_line(tag)


def _app() -> App:
    app = App(
        name=f"python -m {__package__}",
        help=__doc__,
        print_error=False,
        exit_on_error=False,
        result_action="return_value",
    )
    app.command(_bundle, name="bundle")
    app.command(_github, name="github")
    app.command(_verify, name="verify")
    app.command(_predecessor, name="predecessor")
    return app


def main(argv: tuple[str, ...] | None = None) -> None:
    """Run publication effects and observations from one explicit command tree."""
    try:
        _app()(tuple(sys.argv[1:] if argv is None else argv))
    except (
        github.GitHubPublishError,
        github_observer.GitHubProofError,
        PublicationError,
        ValueError,
    ) as error:
        presentation.write_stderr(f"{error}\n")
        raise SystemExit(1) from None
    except Exception as error:
        presentation.write_stderr(f"{error}\n")
        raise SystemExit(2) from error


if __name__ == "__main__":
    main()
