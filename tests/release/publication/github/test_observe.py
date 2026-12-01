"""GitHub hosted release and CI observation contracts."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING
from typing import cast

import pytest

from openai_responses_proxy import product_identity
from tests.release.artifact.fixtures import RETIRED_PLATFORM
from tests.release.artifact.fixtures import release_bundle
from tests.release.artifact.fixtures import version_before
from tools.release.artifact import format as release_assets
from tools.release.publication.github import observe as github

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class GitHubObservationContracts:
    """Normalize exact hosted identities within one Forge boundary."""

    @staticmethod
    def _github_fixture(
        commit: str,
    ) -> tuple[
        list[dict[str, object]],
        dict[int, list[dict[str, object]]],
        dict[str, object],
        dict[str, bytes],
    ]:
        runs: list[dict[str, object]] = [
            {
                "id": 1,
                "name": "Verify",
                "path": ".github/workflows/verify.yml",
                "event": "push",
                "head_branch": "v1.2.3",
                "head_sha": commit,
                "status": "completed",
                "conclusion": "success",
            }
        ]
        jobs: dict[int, list[dict[str, object]]] = {
            1: [
                {"name": name, "status": "completed", "conclusion": "success"}
                for name in github.DEFAULT_REQUIRED_JOBS
            ]
        }
        release: dict[str, object] = {
            "id": 3,
            "tag_name": "v1.2.3",
            "name": "OpenAI Responses Proxy v1.2.3",
            "draft": False,
            "prerelease": False,
            "published_at": "2026-07-29T00:00:00Z",
        }
        assets = release_bundle()
        return (runs, jobs, release, assets)

    @staticmethod
    def _normalize_github(
        commit: str,
        fixture: tuple[
            list[dict[str, object]],
            dict[int, list[dict[str, object]]],
            dict[str, object],
            dict[str, bytes],
        ],
    ) -> dict[str, object]:
        runs, jobs, release, assets = fixture
        return github.normalize(
            repository="owner/repo",
            tag="v1.2.3",
            commit_oid=commit,
            runs=runs,
            jobs=jobs,
            release=release,
            assets=assets,
        )

    def test_github_requires_exact_verify_run_and_release_record(self) -> None:
        commit = "a" * 40
        runs, jobs, release, assets = self._github_fixture(commit)
        result = self._normalize_github(commit, (runs, jobs, release, assets))
        ci = cast("dict[str, object]", result["ci"])
        release_result = cast("dict[str, object]", result["release"])
        assert ci["status"] == "success"
        assert release_result["commit_oid"] == commit
        runs[0]["head_sha"] = "b" * 40
        with pytest.raises(github.GitHubProofError):
            self._normalize_github(commit, (runs, jobs, release, assets))

    def test_github_tag_push_remains_unique_after_release_event(self) -> None:
        commit = "a" * 40
        runs, jobs, release, assets = self._github_fixture(commit)
        runs.append(dict(runs[0], id=2, event="release"))

        result = self._normalize_github(commit, (runs, jobs, release, assets))

        assert cast("dict[str, object]", result["ci"])["id"] == 1

    def test_github_selects_the_newest_published_ancestor_before_the_candidate(
        self, *, mocker: MockerFixture
    ) -> None:
        """Resolve one immutable predecessor instead of inheriting GitHub's latest pointer."""
        releases = [
            {"tag_name": "v3.1.1", "draft": False, "prerelease": False},
            {"tag_name": "v3.1.0", "draft": False, "prerelease": False},
            {"tag_name": "v3.0.5", "draft": False, "prerelease": False},
            {"tag_name": "v4.0.0", "draft": True, "prerelease": False},
        ]
        mocker.patch.object(github, "_api_pages", return_value=[releases])
        merge_base = mocker.patch.object(
            subprocess,
            "run",
            side_effect=(
                subprocess.CompletedProcess((), 1, "", ""),
                subprocess.CompletedProcess((), 0, "", ""),
            ),
        )
        assert github.published_predecessor(repository="owner/repo", version="3.1.2") == "v3.1.0"
        assert [call.args[0][-2] for call in merge_base.call_args_list] == [
            "refs/tags/v3.1.1^{commit}",
            "refs/tags/v3.1.0^{commit}",
        ]

    def test_github_predecessor_selection_rejects_ambiguous_or_missing_history(
        self, *, mocker: MockerFixture, subtests: pytest.Subtests
    ) -> None:
        """Fail closed when hosted release records cannot name one local ancestor."""
        cases = (
            (
                [
                    {"tag_name": "v3.1.0", "draft": False, "prerelease": False},
                    {"tag_name": "v3.1.0", "draft": False, "prerelease": False},
                ],
                (0, 0),
                "ambiguous",
            ),
            ([{"tag_name": "v4.0.0", "draft": False, "prerelease": False}], (), "unavailable"),
        )
        for releases, statuses, message in cases:
            mocker.patch.object(github, "_api_pages", return_value=[releases])
            mocker.patch.object(
                subprocess,
                "run",
                side_effect=[
                    subprocess.CompletedProcess((), status, "", "") for status in statuses
                ],
            )
            with (
                subtests.test(message=message),
                pytest.raises(github.GitHubProofError, match=message),
            ):
                github.published_predecessor(repository="owner/repo", version="3.1.2")

    @pytest.mark.parametrize(
        ("repository", "version"),
        [("", "3.1.2"), ("owner/repo", "03.1.2"), ("owner/repo", "v3.1.2")],
    )
    def test_github_predecessor_request_requires_a_repository_and_strict_version(
        self, repository: str, version: str, *, mocker: MockerFixture
    ) -> None:
        """Refuse a malformed candidate before any hosted read."""
        pages = mocker.patch.object(github, "_api_pages")
        with pytest.raises(github.GitHubProofError, match="request is invalid"):
            github.published_predecessor(repository=repository, version=version)
        pages.assert_not_called()

    def test_github_predecessor_rejects_a_published_tag_outside_the_release_grammar(
        self, *, mocker: MockerFixture
    ) -> None:
        """A published release named by a non-canonical tag cannot become the predecessor."""
        releases = [{"tag_name": "v03.1.0", "draft": False, "prerelease": False}]
        mocker.patch.object(github, "_api_pages", return_value=[releases])
        with pytest.raises(github.GitHubProofError, match="published release tag is invalid"):
            github.published_predecessor(repository="owner/repo", version="3.1.2")

    def test_github_collection_binds_api_tag_object_to_fetched_identity(
        self, *, mocker: MockerFixture
    ) -> None:
        commit = "a" * 40
        tag_object = "b" * 40
        runs, _, _, asset_bytes = self._github_fixture(commit)
        responses = [
            {"ref": "refs/tags/v1.2.3", "object": {"type": "tag", "sha": tag_object}},
            {"tag": "v1.2.3", "sha": tag_object, "object": {"type": "commit", "sha": commit}},
            {"workflow_runs": runs},
            {
                "jobs": [
                    {"name": name, "status": "completed", "conclusion": "success"}
                    for name in github.DEFAULT_REQUIRED_JOBS
                ]
            },
            {
                "id": 3,
                "tag_name": "v1.2.3",
                "name": "OpenAI Responses Proxy v1.2.3",
                "draft": False,
                "prerelease": False,
                "published_at": "2026-07-29T00:00:00Z",
                "assets": [
                    {"name": name, "url": f"https://api.example/assets/{index}"}
                    for index, name in enumerate(asset_bytes, 1)
                ],
            },
        ]
        mocker.patch.object(github.hosted, "executable", return_value="gh")
        mocker.patch.object(github, "_api", side_effect=responses[:2])
        mocker.patch.object(
            github,
            "_api_pages",
            side_effect=[
                [{"workflow_runs": [runs[0]]}],
                [{"jobs": responses[3]["jobs"]}],
                [[responses[4]]],
            ],
        )
        mocker.patch.object(github.hosted, "api_bytes", side_effect=list(asset_bytes.values()))
        github.collect(
            repository="owner/repo", tag="v1.2.3", tag_object_oid=tag_object, commit_oid=commit
        )
        responses[0] = {"object": {"type": "tag", "sha": "c" * 40}}
        mocker.patch.object(github.hosted, "executable", return_value="gh")
        mocker.patch.object(github, "_api", side_effect=responses[:1])
        with pytest.raises(github.GitHubProofError):
            github.collect(
                repository="owner/repo", tag="v1.2.3", tag_object_oid=tag_object, commit_oid=commit
            )

    @pytest.mark.parametrize("current", [False, True], ids=["predecessor", "current"])
    def test_github_collection_of_a_release_that_carries_a_retired_platform(
        self, *, current: bool, mocker: MockerFixture
    ) -> None:
        """A predecessor's retired assets stay undownloaded; a current release refuses them (D4)."""
        since = product_identity.RELEASE_PLATFORMS_SINCE
        version = since if current else version_before(since)
        tag, commit, tag_object = f"v{version}", "a" * 40, "b" * 40
        published = release_bundle(
            (*release_assets.RELEASE_PLATFORMS, RETIRED_PLATFORM), version=version
        )
        records = [
            {"name": name, "url": f"https://api.example/assets/{index}"}
            for index, name in enumerate(published, 1)
        ]
        content = {record["url"]: published[record["name"]] for record in records}
        run = {
            "id": 1,
            "name": "Verify",
            "path": ".github/workflows/verify.yml",
            "event": "push",
            "head_branch": tag,
            "head_sha": commit,
            "status": "completed",
            "conclusion": "success",
        }
        jobs = [
            {"name": name, "status": "completed", "conclusion": "success"}
            for name in github.DEFAULT_REQUIRED_JOBS
        ]
        release = {
            "id": 3,
            "tag_name": tag,
            "name": product_identity.release_title(tag),
            "draft": False,
            "prerelease": False,
            "published_at": "2026-07-29T00:00:00Z",
            "assets": records,
        }
        mocker.patch.object(github.hosted, "executable", return_value="gh")
        mocker.patch.object(
            github,
            "_api",
            side_effect=[
                {"ref": f"refs/tags/{tag}", "object": {"type": "tag", "sha": tag_object}},
                {"tag": tag, "sha": tag_object, "object": {"type": "commit", "sha": commit}},
            ],
        )
        mocker.patch.object(
            github,
            "_api_pages",
            side_effect=[[{"workflow_runs": [run]}], [{"jobs": jobs}], [[release]]],
        )
        download = mocker.patch.object(
            github.hosted, "api_bytes", side_effect=lambda command, **_: content[command[-1]]
        )

        def collect() -> dict[str, object]:
            return github.collect(
                repository="owner/repo", tag=tag, tag_object_oid=tag_object, commit_oid=commit
            )

        if current:
            with pytest.raises(github.GitHubProofError, match="unknown files"):
                collect()
            download.assert_not_called()
            return
        supported = release_assets.release_asset_names(version, release_assets.RELEASE_PLATFORMS)
        assert set(cast("dict[str, str]", collect()["assets"])) == supported
        assert {call.args[0][-1] for call in download.call_args_list} == {
            record["url"] for record in records if record["name"] in supported
        }

    def test_github_malformed_boundaries_and_hosted_transport_fail_closed(
        self, subtests: pytest.Subtests, *, mocker: MockerFixture
    ) -> None:
        commit, tag_object = ("a" * 40, "b" * 40)
        runs, jobs, release, assets = self._github_fixture(commit)
        cases = (
            ("run-id", lambda: runs[0].update(id=True)),
            ("incomplete-job", lambda: jobs[1][0].update(status="queued")),
            ("release-id", lambda: release.update(id=True)),
        )
        for name, mutate in cases:
            runs, jobs, release, assets = self._github_fixture(commit)
            mutate()
            with subtests.test(name=name), pytest.raises(github.GitHubProofError):
                self._normalize_github(commit, (runs, jobs, release, assets))
        for helper, value in ((github._mapping, []), (github._mappings, {})):
            with pytest.raises(github.GitHubProofError):
                helper(value, "malformed")
        mocker.patch.object(github.hosted, "executable", return_value="gh")
        mocker.patch.object(github.hosted, "api_json", return_value={})
        with pytest.raises(github.GitHubProofError):
            github._api_pages("endpoint")
        mocker.patch.object(github.hosted, "executable", return_value="gh")
        mocker.patch.object(github.hosted, "api_json", return_value={})
        assert github._api("endpoint") == {}
        responses = [
            {"ref": "refs/tags/v1.2.3", "object": {"type": "tag", "sha": tag_object}},
            {"tag": "wrong", "sha": tag_object, "object": {"type": "commit", "sha": commit}},
        ]
        mocker.patch.object(github, "_api", side_effect=responses)
        with pytest.raises(github.GitHubProofError, match="tag identity"):
            github.collect(
                repository="owner/repo", tag="v1.2.3", tag_object_oid=tag_object, commit_oid=commit
            )

    def test_github_required_job_duplicates_fail_closed(self) -> None:
        commit = "a" * 40
        runs, github_jobs, github_release, github_assets = self._github_fixture(commit)
        duplicated = github.DEFAULT_REQUIRED_JOBS[0]
        github_jobs[1].append({"name": duplicated, "status": "completed", "conclusion": "success"})
        with pytest.raises(github.GitHubProofError):
            self._normalize_github(commit, (runs, github_jobs, github_release, github_assets))

    def test_github_provider_candidates_and_release_identity_fail_closed(
        self, subtests: pytest.Subtests
    ) -> None:
        commit = "a" * 40
        runs, github_jobs, github_release, github_assets = self._github_fixture(commit)
        for mutation in (
            lambda: runs.append(dict(runs[0], id=4)),
            lambda: github_release.update(published_at=None),
        ):
            runs[:] = runs[:2]
            github_release.update(published_at="2026-07-29T00:00:00Z")
            mutation()
            with (
                subtests.test(runs=runs, release=github_release),
                pytest.raises(github.GitHubProofError),
            ):
                self._normalize_github(commit, (runs, github_jobs, github_release, github_assets))


class GitHubTagRunContracts:
    """Select the one passed tag run before anything is published (release-publication-gate D1)."""

    @staticmethod
    def _run(commit: str, **changes: object) -> dict[str, object]:
        run: dict[str, object] = {
            "id": 1,
            "name": "Verify",
            "path": ".github/workflows/verify.yml",
            "event": "push",
            "head_branch": "v1.2.3",
            "head_sha": commit,
            "status": "completed",
            "conclusion": "success",
        }
        return {**run, **changes}

    @staticmethod
    def _jobs(**changes: object) -> list[dict[str, object]]:
        return [
            {"name": name, "status": "completed", "conclusion": "success", **changes}
            for name in github.DEFAULT_REQUIRED_JOBS
        ]

    def test_passed_tag_run_is_selected_with_its_required_jobs(self) -> None:
        commit = "a" * 40
        run_id, statuses = github.passed_tag_run(
            tag="v1.2.3", commit_oid=commit, runs=[self._run(commit)], jobs={1: self._jobs()}
        )
        assert run_id == 1
        assert statuses == dict.fromkeys(github.DEFAULT_REQUIRED_JOBS, "success")

    @pytest.mark.parametrize(
        ("runs", "jobs"),
        [
            pytest.param([], {}, id="missing"),
            pytest.param([{"head_sha": "b" * 40}], {}, id="other-commit"),
            pytest.param([{"status": "in_progress", "conclusion": None}], {}, id="running"),
            pytest.param([{"conclusion": "failure"}], {}, id="failed"),
            pytest.param([{}, {"id": 2}], {}, id="ambiguous"),
            pytest.param([{}], {"status": "queued"}, id="job-incomplete"),
            pytest.param([{}], {"conclusion": "skipped"}, id="job-skipped"),
        ],
    )
    def test_unpassed_tag_run_is_refused(
        self, runs: list[dict[str, object]], jobs: dict[str, object]
    ) -> None:
        commit = "a" * 40
        with pytest.raises(github.GitHubProofError):
            github.passed_tag_run(
                tag="v1.2.3",
                commit_oid=commit,
                runs=[self._run(commit, **changes) for changes in runs],
                jobs={1: self._jobs(**jobs), 2: self._jobs(**jobs)},
            )

    def test_tag_run_is_read_once_through_the_hosted_api(self, *, mocker: MockerFixture) -> None:
        commit = "a" * 40
        pages = mocker.patch.object(
            github,
            "_object_pages",
            side_effect=[[self._run(commit)], self._jobs()],
        )

        assert github.tag_run(repository="owner/repo", tag="v1.2.3", commit_oid=commit) == 1
        assert [call.args[0] for call in pages.call_args_list] == [
            "repos/owner/repo/actions/workflows/verify.yml/runs?branch=v1.2.3&per_page=100",
            "repos/owner/repo/actions/runs/1/jobs?per_page=100",
        ]
