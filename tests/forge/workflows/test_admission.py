"""Event, trust-role and branch admission across the peer projections."""

import re
import subprocess

import pytest

from tests.forge.workflows.fixtures import _load_yaml
from tests.forge.workflows.fixtures import _mapping
from tests.forge.workflows.fixtures import _sequence
from tests.forge.workflows.fixtures import _string
from tests.quality.fixtures import ROOT


@pytest.mark.repository_toolchain
@pytest.mark.parametrize(
    ("result", "allowed"),
    [("success", True), ("failure", False), ("cancelled", False), ("skipped", False)],
)
def test_branch_admission_rejects_any_incomplete_reusable_verification(
    result: str, *, allowed: bool
) -> None:
    """Keep one required branch check absent on release and fail closed on skipped proof."""
    path = ROOT / ".github/workflows/admission.yml"
    assert path.is_file(), "branch admission workflow is missing"
    branch = _load_yaml(path)
    assert branch["on"] == {
        "pull_request": {"branches": ["dev", "main"]},
        "push": {"branches": ["dev", "main"]},
    }
    jobs = _mapping(branch["jobs"])
    assert set(jobs) == {"verify", "admission"}
    assert _mapping(jobs["verify"]) == {
        "name": "Verify branch source",
        "uses": "./.github/workflows/verify.yml",
    }
    admission = _mapping(jobs["admission"])
    assert admission["name"] == "Admission"
    assert admission["needs"] == "verify"
    assert admission["if"] == "always()"
    steps = _sequence(admission["steps"])
    assert len(steps) == 1
    step = _mapping(steps[0])
    assert _mapping(step["env"])["VERIFY_RESULT"] == "${{ needs.verify.result }}"
    completed = subprocess.run(
        ("bash", "-e", "-c", _string(step["run"])),
        check=False,
        env={"VERIFY_RESULT": result},
    )
    assert (completed.returncode == 0) is allowed

    verify = _load_yaml(ROOT / ".github/workflows/verify.yml")
    verify_triggers = _mapping(verify["on"])
    assert "workflow_call" in verify_triggers
    assert "pull_request" not in verify_triggers
    assert verify_triggers["push"] == {"tags": ["v*"]}
    assert _mapping(_mapping(verify_triggers["workflow_call"])["secrets"]) == {
        "CODEX_RESPONSES_PROXY_RELEASE_ASSET_SIGNING_KEY": {"required": "false"},
    }


def test_forge_workflows_partition_review_accepted_and_release_proof() -> None:
    """Project the same lifecycle contexts without duplicate proposal pipelines."""
    github = _load_yaml(ROOT / ".github/workflows/verify.yml")
    github_triggers = github["on"]
    assert github_triggers == {
        "workflow_call": {
            "secrets": {
                "CODEX_RESPONSES_PROXY_RELEASE_ASSET_SIGNING_KEY": {"required": "false"},
            }
        },
        "push": {"tags": ["v*"]},
        "release": {"types": ["published"]},
        "workflow_dispatch": {
            "inputs": {
                "release_tag": {
                    "description": "Published vMAJOR.MINOR.PATCH tag to verify",
                    "required": "true",
                    "type": "string",
                }
            }
        },
    }
    github_jobs = _mapping(github["jobs"])
    product_proof = (
        "(github.event_name == 'pull_request' && github.base_ref == 'dev') || "
        "(github.event_name == 'push' && github.ref == 'refs/heads/dev')"
    )
    for job_id in (
        "source-and-governance",
        "python",
        "python-quality",
        "performance",
    ):
        assert _mapping(github_jobs[job_id])["if"] == product_proof
    native_proof = product_proof + " || (github.event_name == 'push' && github.ref_type == 'tag')"
    for job_id in ("native-assets", "native-linux", "native-linux-lifecycle"):
        assert _mapping(github_jobs[job_id])["if"] == native_proof
    compatibility = _mapping(github_jobs["release-compatibility"])
    assert compatibility["if"] == product_proof
    product_sha = "${{ github.event.pull_request.head.sha || github.sha }}"
    for job_id in (
        "python-matrix",
        "source-and-governance",
        "python",
        "python-quality",
        "performance",
        "native-assets",
        "native-linux",
        "native-linux-lifecycle",
        "release-compatibility",
    ):
        checkout = next(
            _mapping(step)
            for step in _sequence(_mapping(github_jobs[job_id])["steps"])
            if str(_mapping(step).get("uses", "")).startswith("actions/checkout@")
        )
        assert _mapping(checkout["with"])["ref"] == product_sha
    assert _mapping(github_jobs["accepted-source"])["if"] == (
        "github.event_name == 'push' && github.ref_type == 'branch'"
    )
    assert _mapping(github_jobs["promotion"])["if"] == (
        "github.event_name == 'pull_request' && github.base_ref == 'main' && "
        "github.head_ref == 'dev'"
    )
    assert _mapping(github_jobs["tag-metadata"])["if"] == (
        "github.event_name == 'push' && github.ref_type == 'tag'"
    )
    tag_steps = _sequence(_mapping(github_jobs["tag-metadata"])["steps"])
    assert any(
        re.fullmatch(r"jdx/mise-action@[0-9a-f]{40}", str(_mapping(step).get("uses", "")))
        for step in tag_steps
    )


def test_commit_event_inputs_reach_each_governance_context() -> None:
    github = _load_yaml(ROOT / ".github/workflows/verify.yml")
    jobs = _mapping(github["jobs"])
    job = _mapping(jobs["commit-admission"])
    assert job["if"] == ("github.event_name == 'pull_request' || github.event_name == 'push'")
    steps = [_mapping(step) for step in _sequence(job["steps"])]
    (admission,) = [step for step in steps if "hook commit-range" in str(step.get("run", ""))]
    command = _string(admission["run"])
    assert "--target-ref" in command
    assert "--trusted-baseline" in command
    assert "--proposed-head" in command
    assert "--remote-head" in command
    assert '--remote "$OPENAI_RESPONSES_PROXY_COMMIT_PEER"' in command
    environment = _mapping(admission["env"])
    assert environment["OPENAI_RESPONSES_PROXY_COMMIT_HEAD"] == (
        "${{ github.event.pull_request.head.sha || github.sha }}"
    )
    assert environment["OPENAI_RESPONSES_PROXY_COMMIT_BASE"] == (
        "${{ github.ref_type == 'tag' && github.sha || github.event.pull_request.base.sha "
        "|| github.event.before }}"
    )
    assert environment["OPENAI_RESPONSES_PROXY_COMMIT_TARGET"] == (
        "${{ github.event_name == 'pull_request' && format('refs/heads/{0}', github.base_ref) "
        "|| github.ref }}"
    )
    assert environment["OPENAI_RESPONSES_PROXY_COMMIT_PEER"] == "github"
    branch = _mapping(jobs["branch-proof"])
    assert "commit-admission" in _sequence(branch["needs"])
