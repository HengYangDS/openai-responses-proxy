"""GitLab hosted release and CI observation contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import cast

import pytest

from tests.release.artifact.fixtures import RETIRED_PLATFORM
from tests.release.artifact.fixtures import release_bundle
from tools.release.artifact import format as release_assets
from tools.release.publication.gitlab import observe as gitlab

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class GitLabObservationContracts:
    """Normalize exact hosted identities within one Forge boundary."""

    @staticmethod
    def _gitlab_job(name: str, commit: str, pipeline_id: int = 7) -> dict[str, object]:
        return {
            "name": name,
            "status": "success",
            "allow_failure": False,
            "ref": "v1.2.3",
            "tag": True,
            "pipeline": {"id": pipeline_id, "sha": commit, "ref": "v1.2.3", "source": "push"},
            "commit": {"id": commit},
        }

    @staticmethod
    def _normalize_gitlab(
        commit: str,
        fixture: tuple[
            dict[str, object], list[dict[str, object]], dict[str, object], dict[str, bytes]
        ],
    ) -> dict[str, object]:
        pipeline, jobs, release, assets = fixture
        return gitlab.normalize(
            repository="group/repo",
            tag="v1.2.3",
            commit_oid=commit,
            pipeline=pipeline,
            jobs=jobs,
            release=release,
            assets=assets,
        )

    @staticmethod
    def _gitlab_fixture(
        commit: str,
    ) -> tuple[dict[str, object], list[dict[str, object]], dict[str, object], dict[str, bytes]]:
        pipeline: dict[str, object] = {
            "id": 7,
            "sha": commit,
            "ref": "v1.2.3",
            "tag": True,
            "source": "push",
            "status": "success",
        }
        jobs = [
            GitLabObservationContracts._gitlab_job(name, commit)
            for name in gitlab.DEFAULT_REQUIRED_JOBS
        ]
        release: dict[str, object] = {
            "tag_name": "v1.2.3",
            "name": "OpenAI Responses Proxy v1.2.3",
            "commit": {"id": commit},
            "upcoming_release": False,
            "description": (
                "Provider-native source release. See CHANGELOG.md for user-relevant changes."
            ),
            "evidences": [{"sha": "f" * 40}],
        }
        return (pipeline, jobs, release, release_bundle())

    def test_gitlab_requires_exact_tag_pipeline_jobs_and_release(self) -> None:
        commit = "a" * 40
        pipeline, jobs, release, assets = self._gitlab_fixture(commit)
        result = self._normalize_gitlab(commit, (pipeline, jobs, release, assets))
        ci = cast("dict[str, object]", result["ci"])
        assert ci["status"] == "success"
        jobs[-1]["allow_failure"] = True
        with pytest.raises(gitlab.GitLabProofError):
            self._normalize_gitlab(commit, (pipeline, jobs, release, assets))

    def test_gitlab_leaves_out_a_predecessor_s_retired_platform(self) -> None:
        """The fixture's 1.2.3 predates RELEASE_PLATFORMS_SINCE (D4)."""
        commit = "a" * 40
        pipeline, jobs, release, _ = self._gitlab_fixture(commit)
        assert release_assets.predates_release_platforms("1.2.3")
        published = release_bundle((*release_assets.RELEASE_PLATFORMS, RETIRED_PLATFORM))

        result = self._normalize_gitlab(commit, (pipeline, jobs, release, published))

        assert set(cast("dict[str, str]", result["assets"])) == release_assets.release_asset_names(
            "1.2.3", release_assets.RELEASE_PLATFORMS
        )

    def test_gitlab_collection_and_malformed_boundaries_fail_closed(
        self, *, mocker: MockerFixture
    ) -> None:
        commit, tag_object = ("a" * 40, "b" * 40)
        pipeline, jobs, release, asset_bytes = self._gitlab_fixture(commit)
        release["assets"] = {
            "links": [
                {"name": name, "url": f"https://gitlab.example/assets/{index}"}
                for index, name in enumerate(asset_bytes, 1)
            ]
        }
        tag_record = {"name": "v1.2.3", "target": tag_object, "commit": {"id": commit}}
        api = mocker.patch.object(gitlab, "_api", side_effect=[tag_record, pipeline])
        mocker.patch.object(gitlab.hosted, "executable", return_value="glab")
        download = mocker.patch.object(
            gitlab.hosted, "api_bytes", side_effect=list(asset_bytes.values())
        )
        mocker.patch.object(gitlab, "_api_pages", side_effect=[[pipeline], jobs, [release]])
        result = gitlab.collect(
            api_base="https://gitlab.example/api/v4/",
            repository="group/repo",
            tag="v1.2.3",
            tag_object_oid=tag_object,
            commit_oid=commit,
        )
        assert result["repository"] == "group/repo"
        assert api.call_args_list[0].args[0] == (
            "https://gitlab.example/api/v4/projects/group%2Frepo/repository/tags/v1.2.3"
        )
        assert [call.args[0] for call in download.call_args_list] == [
            ("glab", "api", "--method", "GET", f"https://gitlab.example/assets/{index}")
            for index in range(1, len(asset_bytes) + 1)
        ]
        with pytest.raises(gitlab.GitLabProofError):
            self._normalize_gitlab(
                commit, (pipeline, [{"name": "not-required"}, *jobs[:-1]], release, asset_bytes)
            )
        wrong_commit = {**tag_record, "commit": {"id": "0" * 40}}
        mocker.patch.object(gitlab, "_api", return_value=wrong_commit)
        with pytest.raises(gitlab.GitLabProofError, match="commit differs"):
            gitlab.collect(
                api_base="https://gitlab.example/api/v4",
                repository="group/repo",
                tag="v1.2.3",
                tag_object_oid=tag_object,
                commit_oid=commit,
            )
        mocker.patch.object(gitlab, "_api", side_effect=[tag_record, {**pipeline, "id": 8}])
        mocker.patch.object(gitlab, "_api_pages", return_value=[pipeline])
        with pytest.raises(gitlab.GitLabProofError, match="detail identity"):
            gitlab.collect(
                api_base="https://gitlab.example/api/v4",
                repository="group/repo",
                tag="v1.2.3",
                tag_object_oid=tag_object,
                commit_oid=commit,
            )
        for value in ([], None):
            with pytest.raises(gitlab.GitLabProofError):
                gitlab._mapping(value, "malformed")
        for value in ([], {}):
            with pytest.raises(gitlab.GitLabProofError):
                gitlab._stable_id(value)
        for value, expected in (([1], [1]), ({"id": 1}, [{"id": 1}])):
            assert gitlab._page_items(value) == expected
        with pytest.raises(gitlab.GitLabProofError):
            gitlab._page_items("wrong")
        with pytest.raises(gitlab.GitLabProofError):
            gitlab._evidence({})
        with pytest.raises(gitlab.GitLabProofError, match="HTTP"):
            gitlab.collect(
                api_base="file:///tmp",
                repository="group/repo",
                tag="v1.2.3",
                tag_object_oid=tag_object,
                commit_oid=commit,
            )
        pipeline, jobs, release, assets = self._gitlab_fixture(commit)
        for mutation in (
            lambda pipeline, _jobs, _release: pipeline.update(yaml_errors="bad"),
            lambda _pipeline, jobs, _release: jobs[0].update(ref="wrong"),
            lambda _pipeline, jobs, _release: jobs[0].update(commit={"id": "0" * 40}),
            lambda _pipeline, _jobs, release: release.update(commit={"id": "0" * 40}),
            lambda _pipeline, _jobs, release: release.update(evidences=[{"sha": ""}]),
        ):
            pipeline, jobs, release, assets = self._gitlab_fixture(commit)
            mutation(pipeline, jobs, release)
            with pytest.raises(gitlab.GitLabProofError):
                self._normalize_gitlab(commit, (pipeline, jobs, release, assets))

    def test_gitlab_cli_transport_and_pagination_translate_failures(
        self, *, mocker: MockerFixture
    ) -> None:
        completed = mocker.Mock(stdout='[{"id":1}]\n{"id":2}\n')
        mocker.patch.object(gitlab.hosted, "executable", return_value="glab")
        mocker.patch.object(gitlab.subprocess, "run", return_value=completed)
        assert gitlab._api_pages("endpoint") == [{"id": 1}, {"id": 2}]
        mocker.stopall()
        mocker.patch.object(gitlab.hosted, "executable", return_value="glab")
        mocker.patch.object(gitlab.hosted, "api_json", return_value={})
        assert gitlab._api("endpoint") == {}
        mocker.stopall()
        for failure in (OSError("missing"), ValueError("bad")):
            mocker.patch.object(gitlab.hosted, "executable", return_value="glab")
            mocker.patch.object(gitlab.subprocess, "run", side_effect=failure) if isinstance(
                failure, OSError
            ) else mocker.patch.object(gitlab.json, "loads", side_effect=failure)
            with pytest.raises(gitlab.GitLabProofError):
                gitlab._api_pages("endpoint")
            mocker.stopall()

    def test_gitlab_required_job_duplicates_fail_closed(self) -> None:
        commit = "a" * 40
        pipeline, jobs, release, gitlab_assets = self._gitlab_fixture(commit)
        jobs.append(self._gitlab_job(gitlab.DEFAULT_REQUIRED_JOBS[0], commit))
        with pytest.raises(gitlab.GitLabProofError):
            self._normalize_gitlab(commit, (pipeline, jobs, release, gitlab_assets))

    def test_gitlab_provider_candidates_and_release_identity_fail_closed(
        self, subtests: pytest.Subtests
    ) -> None:
        commit = "a" * 40
        pipeline, jobs, release, assets = self._gitlab_fixture(commit)
        for mutation in (
            lambda: pipeline.update(source="web"),
            lambda: release.update(description="wrong"),
            lambda: release.update(evidences=[{"sha": "f" * 40}, {"sha": "e" * 40}]),
        ):
            pipeline.update(source="push")
            release.update(
                description=(
                    "Provider-native source release. See CHANGELOG.md for user-relevant changes."
                ),
                evidences=[{"sha": "f" * 40}],
            )
            mutation()
            with (
                subtests.test(pipeline=pipeline, release=release),
                pytest.raises(gitlab.GitLabProofError),
            ):
                self._normalize_gitlab(commit, (pipeline, jobs, release, assets))


class GitLabTagPipelineContracts:
    """Select the one passed tag pipeline before anything is published.

    release-publication-gate D1.
    """

    @staticmethod
    def _readers(
        commit: str, overrides: dict[str, object] | None = None
    ) -> tuple[list[str], gitlab.ObjectReader, gitlab.ItemsReader]:
        pipeline: dict[str, object] = {
            "id": 7,
            "sha": commit,
            "ref": "v1.2.3",
            "tag": True,
            "source": "push",
            "status": "success",
        }
        given = overrides or {}
        records: dict[str, object] = {
            "/repository/tags/v1.2.3": given.get(
                "tag", {"name": "v1.2.3", "commit": {"id": commit}}
            ),
            "/pipelines/7": given.get("detail", pipeline),
        }
        jobs = [
            GitLabObservationContracts._gitlab_job(name, commit)
            for name in gitlab.DEFAULT_REQUIRED_JOBS
        ]
        lists: dict[str, object] = {
            f"/pipelines?ref=v1.2.3&sha={commit}": given.get("pipelines", [pipeline]),
            "/pipelines/7/jobs": given.get("jobs", jobs),
        }
        read: list[str] = []

        def one(endpoint: str) -> object:
            read.append(endpoint)
            return next(value for key, value in records.items() if key in endpoint)

        def items(endpoint: str) -> list[object]:
            read.append(endpoint)
            return list(
                cast("list[object]", next(v for key, v in lists.items() if key in endpoint))
            )

        return read, one, items

    def test_passed_tag_pipeline_is_selected_through_the_given_readers(self) -> None:
        commit = "a" * 40
        read, one, items = self._readers(commit)

        pipeline_id = gitlab.tag_pipeline(
            api_base="https://gitlab.example/api/v4",
            project="101",
            tag="v1.2.3",
            commit_oid=commit,
            read_object=one,
            read_items=items,
        )

        assert pipeline_id == 7
        assert read == [
            "https://gitlab.example/api/v4/projects/101/repository/tags/v1.2.3",
            f"https://gitlab.example/api/v4/projects/101/pipelines?ref=v1.2.3&sha={commit}&per_page=100",
            "https://gitlab.example/api/v4/projects/101/pipelines/7",
            "https://gitlab.example/api/v4/projects/101/pipelines/7/jobs?per_page=100&include_retried=false",
        ]

    @pytest.mark.parametrize(
        "case",
        ["tag-commit", "missing", "ambiguous", "running", "failed", "job-failed", "job-optional"],
    )
    def test_unpassed_tag_pipeline_is_refused(self, case: str) -> None:
        commit = "a" * 40
        listed = {"id": 7, "sha": commit, "ref": "v1.2.3", "source": "push"}
        job = GitLabObservationContracts._gitlab_job(gitlab.DEFAULT_REQUIRED_JOBS[0], commit)
        detail = {
            "id": 7,
            "sha": commit,
            "ref": "v1.2.3",
            "tag": True,
            "source": "push",
            "status": "success",
        }
        cases: dict[str, dict[str, object]] = {
            "tag-commit": {"tag": {"name": "v1.2.3", "commit": {"id": "b" * 40}}},
            "missing": {"pipelines": []},
            "ambiguous": {"pipelines": [listed, {**listed, "id": 8}]},
            "running": {"detail": {**detail, "status": "running"}},
            "failed": {"detail": {**detail, "status": "failed"}},
            "job-failed": {"jobs": [{**job, "status": "failed"}]},
            "job-optional": {"jobs": [{**job, "allow_failure": True}]},
        }
        _, one, items = self._readers(commit, cases[case])

        with pytest.raises(gitlab.GitLabProofError):
            gitlab.tag_pipeline(
                api_base="https://gitlab.example/api/v4",
                project="101",
                tag="v1.2.3",
                commit_oid=commit,
                read_object=one,
                read_items=items,
            )

    def test_a_pipeline_of_another_source_leaves_the_push_pipeline_selected(self) -> None:
        commit = "a" * 40
        listed = {"id": 7, "sha": commit, "ref": "v1.2.3", "source": "push"}
        _, one, items = self._readers(
            commit, {"pipelines": [listed, {**listed, "id": 8, "source": "web"}]}
        )

        assert (
            gitlab.tag_pipeline(
                api_base="https://gitlab.example/api/v4",
                project="101",
                tag="v1.2.3",
                commit_oid=commit,
                read_object=one,
                read_items=items,
            )
            == 7
        )


def test_observation_completes_an_origin_base_into_the_api_root() -> None:
    """A base copied from the instance address reaches /api/v4, not /projects (F1)."""
    requested: list[str] = []

    def read_object(url: str) -> object:
        requested.append(url)
        raise gitlab.GitLabProofError("stopped after the address check")

    with pytest.raises(gitlab.GitLabProofError, match="stopped after the address check"):
        gitlab.tag_pipeline(
            api_base="https://gitlab.example",
            project="101",
            tag="v1.2.3",
            commit_oid="a" * 40,
            read_object=read_object,
            read_items=lambda _: [],
        )

    assert requested == ["https://gitlab.example/api/v4/projects/101/repository/tags/v1.2.3"]


def test_observation_refuses_an_address_it_cannot_serve() -> None:
    with pytest.raises(gitlab.GitLabProofError, match="/api/v4"):
        gitlab.tag_pipeline(
            api_base="https://gitlab.example/v2",
            project="101",
            tag="v1.2.3",
            commit_oid="a" * 40,
            read_object=lambda _: {},
            read_items=lambda _: [],
        )
