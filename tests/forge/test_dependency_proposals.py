"""One Forge-neutral dependency proposal policy reads every pinned input once."""

from __future__ import annotations

import json
import re
import tomllib
from typing import TYPE_CHECKING

from tests.forge.workflows.fixtures import _mapping
from tests.forge.workflows.fixtures import _sequence
from tests.forge.workflows.fixtures import _strings
from tests.quality.fixtures import ROOT
from tools.quality import release_age

if TYPE_CHECKING:
    from collections.abc import Mapping

POLICY = ROOT / ".config/checks/renovate/renovate.json5"
# Renovate and Dependabot discover repository configuration here; a file at any of these paths
# would let a Forge open proposals that the one policy does not own.
DISCOVERED = (
    "renovate.json",
    "renovate.json5",
    "renovate.jsonc",
    ".renovaterc",
    ".renovaterc.json",
    ".renovaterc.json5",
    ".renovaterc.jsonc",
    ".github/renovate.json",
    ".github/renovate.json5",
    ".github/renovate.jsonc",
    ".github/dependabot.yml",
    ".github/dependabot.yaml",
)
# Native managers read the locks; every digest pin elsewhere in the inputs belongs to one rule.
LOCKS = frozenset({"uv.lock", "package-lock.json", ".config/mise/mise.lock"})
DIGEST_PIN = re.compile(r"@(?:[0-9a-f]{40}|sha256:[0-9a-f]{64})")


def _policy() -> Mapping[str, object]:
    return _mapping(json.loads(POLICY.read_text(encoding="utf-8")))


def _rules(policy: Mapping[str, object], key: str) -> list[Mapping[str, object]]:
    return [_mapping(rule) for rule in _sequence(policy[key])]


_AGE_ROUTES = frozenset(
    {
        "extends",
        "globalExtends",
        "stabilityDays",
        "internalChecksFilter",
        "schedule",
        "minimumConfidence",
        "dependencyDashboardApproval",
        "lockFileMaintenance",
    }
)


def _declared_ages(node: object, path: str = "") -> list[str]:
    """Every place in the policy that declares a release age, or can add or disable one."""
    if isinstance(node, dict):
        found: list[str] = []
        for key, value in node.items():
            # A preset can bring an age of its own, the legacy stabilityDays is one,
            # internalChecksFilter decides whether the age holds anything, and a schedule, a
            # confidence floor, a dashboard approval or lock maintenance would hold or move
            # releases by another rule than the age.
            if str(key).startswith("minimumReleaseAge") or key in _AGE_ROUTES:
                found.append(f"{path}/{key}")
            else:
                found += _declared_ages(value, f"{path}/{key}")
        return found
    if isinstance(node, list):
        return [age for item in node for age in _declared_ages(item, f"{path}[]")]
    return []


def _python_pattern(pattern: str) -> re.Pattern[str]:
    """Compile one Renovate pattern, whose named groups use JavaScript syntax."""
    return re.compile(re.sub(r"\(\?<(?![=!])", "(?P<", pattern))


def _extracted(policy: Mapping[str, object]) -> list[tuple[str, dict[str, str]]]:
    """Every input path and capture that the custom rules extract."""
    inputs = _strings(policy["includePaths"])
    found: list[tuple[str, dict[str, str]]] = []
    for rule in _rules(policy, "customManagers"):
        patterns = [pattern.strip("/") for pattern in _strings(rule["managerFilePatterns"])]
        files = [path for path in inputs if any(re.search(p, path) for p in patterns)]
        assert files, rule["description"]
        for path in files:
            text = (ROOT / path).read_text(encoding="utf-8")
            for pattern in _strings(rule["matchStrings"]):
                for match in _python_pattern(pattern).finditer(text):
                    groups = {k: v for k, v in match.groupdict().items() if v is not None}
                    found.append((path, {**groups, "rule": str(rule["description"])}))
    return found


REFUSED_PROPOSAL_OWNERS = ("renovate", "dependabot")


def test_no_forge_discovers_a_second_proposal_owner() -> None:
    assert [name for name in DISCOVERED if (ROOT / name).exists()] == []
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert [owner for owner in REFUSED_PROPOSAL_OWNERS if owner in package] == []
    workflows = sorted((ROOT / ".github/workflows").glob("*.yml"))
    for projection in workflows:
        text = projection.read_text(encoding="utf-8").lower()
        assert [owner for owner in REFUSED_PROPOSAL_OWNERS if owner in text] == [], projection.name


def test_proposals_serialize_on_one_branch_line() -> None:
    policy = _policy()
    assert policy["baseBranchPatterns"] == ["dev"]
    assert policy["branchPrefix"] == "proposal/dependencies/"
    assert policy["prConcurrentLimit"] == policy["branchConcurrentLimit"] == 1
    # The maintenance run selects one Forge; the repository policy names none.
    assert not {"platform", "endpoint", "repositories", "baseBranches"} & policy.keys()


def test_proposal_commits_follow_the_commit_policy() -> None:
    policy = _policy()
    workspace = tomllib.loads((ROOT / ".ethos/workspace.toml").read_text(encoding="utf-8"))
    assert policy["semanticCommits"] == "enabled"
    assert policy["semanticCommitType"] == "build"
    assert policy["semanticCommitScope"] in workspace["commit_policy"]["scopes"]


# Renovate's configuration schema (45.38.0) types these options as booleans and
# `dependencyDashboard` as an object whose `enabled` flag is a boolean; any other value
# fails the whole policy at configuration validation, so their shape is pinned here.
_BOOLEAN_OPTIONS = (
    "ignoreUnstable",
    "osvVulnerabilityAlerts",
    "automerge",
    "platformAutomerge",
)


def test_policy_option_shapes_follow_the_schema() -> None:
    policy = _policy()
    for name in _BOOLEAN_OPTIONS:
        assert type(policy[name]) is bool, name
    dashboard = _mapping(policy["dependencyDashboard"])
    assert type(dashboard["enabled"]) is bool
    vulnerability = _mapping(policy["vulnerabilityAlerts"])
    assert type(vulnerability["automerge"]) is bool
    for rule in _rules(policy, "packageRules"):
        for name in ("enabled", "automerge"):
            if name in rule:
                assert type(rule[name]) is bool, rule.get("description", name)


def test_policy_reads_authored_inputs_not_forge_projections() -> None:
    policy = _policy()
    assert policy["enabledManagers"] == ["pep621", "npm", "mise", "custom.regex"]
    inputs = _strings(policy["includePaths"])
    assert [path for path in inputs if not (ROOT / path).is_file()] == []
    projections = [path for path in inputs if path.startswith(".github/")]
    assert projections == []


def test_every_digest_pin_is_read_by_exactly_one_rule() -> None:
    policy = _policy()
    found = _extracted(policy)
    pins = 0
    for path in _strings(policy["includePaths"]):
        if path in LOCKS:
            continue
        for pin in DIGEST_PIN.finditer((ROOT / path).read_text(encoding="utf-8")):
            pins += 1
            digest = pin.group(0).removeprefix("@")
            readers = [
                groups
                for found_path, groups in found
                if found_path == path and groups.get("currentDigest") == digest
            ]
            assert len(readers) == 1, (path, digest, readers)
            assert readers[0].get("depName", "") != "", readers[0]
            assert readers[0].get("currentValue", "") != "", readers[0]
    assert pins == sum(1 for _, groups in found if "currentDigest" in groups)


def test_uv_required_version_is_read_with_the_uv_group() -> None:
    policy = _policy()
    uv_config = tomllib.loads((ROOT / ".config/mise/uv.toml").read_text(encoding="utf-8"))
    required = str(uv_config["required-version"]).removeprefix("==")
    readers = [groups for path, groups in _extracted(policy) if path == ".config/mise/uv.toml"]
    assert [groups["currentValue"] for groups in readers] == [required]
    custom = _rules(policy, "customManagers")
    (uv_rule,) = [rule for rule in custom if rule.get("depNameTemplate") == "uv"]
    assert uv_rule["packageNameTemplate"] == "astral-sh/uv"
    groups = [rule for rule in _rules(policy, "packageRules") if rule.get("groupName") == "uv"]
    assert [_strings(rule["matchDepNames"]) for rule in groups] == [["uv", "ghcr.io/astral-sh/uv"]]


def test_release_age_vulnerability_and_automerge_admission() -> None:
    policy = _policy()
    rules = _rules(policy, "packageRules")
    # The release age is one value in hours, declared in the Mise configuration and filled in
    # here by the fix command (tests/quality/test_release_age.py). These assertions read where
    # the policy holds an age and in which unit, never how long it is; only the security-fix
    # rule names an age of its own, zero.
    assert re.fullmatch(r"(0|[1-9]\d*) hours", str(policy["minimumReleaseAge"]))
    assert policy["minimumReleaseAgeBehaviour"] == "timestamp-required"
    assert sorted(_declared_ages(policy)) == [
        "/internalChecksFilter",
        "/minimumReleaseAge",
        "/minimumReleaseAgeBehaviour",
        "/vulnerabilityAlerts/minimumReleaseAge",
    ]
    # Without the strict filter Renovate proposes a release that is still inside the age.
    assert policy["internalChecksFilter"] == "strict"
    vulnerability = _mapping(policy["vulnerabilityAlerts"])
    assert vulnerability["minimumReleaseAge"] == "0 hours"
    # The security rule skips the age only while it can run: it needs the Forge's OSV
    # alerts, and a disabled rule or one with its own schedule proposes nothing in time.
    assert policy["osvVulnerabilityAlerts"] is True
    assert vulnerability.keys() == {
        "description",
        "minimumReleaseAge",
        "groupName",
        "automerge",
        "vulnerabilityFixStrategy",
    }
    # The package managers have age settings of their own, which hold a lock refresh that the
    # policy does not see. Read as uv and npm read them, each holds the declared age, and
    # neither file holds another rule that holds or admits releases: only uv's exemption of
    # single packages, which a security fix younger than the age needs, may stand beside it.
    assert release_age.gaps() == ()
    # Without their own concurrency limits, security fixes skip the proposal queue, as
    # Renovate does by default.
    assert not {"prConcurrentLimit", "branchConcurrentLimit"} & vulnerability.keys()
    assert vulnerability["automerge"] is False
    assert policy["automerge"] is False
    assert policy["platformAutomerge"] is False
    automerged = [rule for rule in rules if rule.get("automerge") is True]
    assert automerged
    for rule in automerged:
        assert set(_strings(rule["matchManagers"])) <= {"pep621", "npm"}
        assert set(_strings(rule["matchUpdateTypes"])) <= {"minor", "patch"}
        assert rule["matchCurrentVersion"] == ">=1.0.0"
    python = [rule for rule in rules if rule.get("matchDepNames") == ["python"]]
    disabled = [rule["matchManagers"] for rule in python if rule.get("enabled") is False]
    assert disabled == [["pep621"]]
    assert [rule["allowedVersions"] for rule in python if "allowedVersions" in rule] == ["<3.15"]


# A datasource that dates a release by a day rather than a time cannot hold it for an age in
# hours: the lookup reads the publisher's release record instead, under the versioning that
# the manager selects for the pin it read.
DAY_DATED = {"node": ("node-version", "github-releases", "nodejs/node")}


def test_day_dated_toolchain_lookups_read_the_publisher() -> None:
    pinned = tomllib.loads((ROOT / ".config/mise/config.toml").read_text(encoding="utf-8"))["tools"]
    rules = _rules(_policy(), "packageRules")
    for tool, (datasource, override, package) in DAY_DATED.items():
        if tool not in pinned:
            continue
        readers = [
            rule for rule in rules if datasource in _strings(rule.get("matchDatasources", []))
        ]
        assert [
            (rule.get("overrideDatasource"), rule.get("overridePackageName")) for rule in readers
        ] == [(override, package)], tool


def test_the_ethos_pin_moves_only_through_ethos() -> None:
    """ETHOS writes its own pin and selects its runtime from it, so no proposal edits the pin."""
    pinned = tomllib.loads((ROOT / ".config/mise/config.toml").read_text(encoding="utf-8"))
    assert "github:HengYangDS/ethos" in pinned["tools"]
    rules = [
        rule
        for rule in _rules(_policy(), "packageRules")
        if "github:HengYangDS/ethos" in _strings(rule.get("matchDepNames", []))
    ]
    assert [(rule["matchManagers"], rule["enabled"]) for rule in rules] == [(["mise"], False)]
