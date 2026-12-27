"""Committed and loaded service-payload identity contracts."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy.lifecycle import generation
from openai_responses_proxy.lifecycle import projection
from openai_responses_proxy.serving import digest
from openai_responses_proxy.serving import identity
from openai_responses_proxy.serving import inventory
from tests.lifecycle.fixtures import FIXTURE_GENERATION
from tests.lifecycle.fixtures import install_context
from tests.lifecycle.fixtures import install_payload

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


class TestServiceIdentity:
    """Bind live service identity to one verified installed projection."""

    def test_runtime_payload_match_uses_one_canonical_field_mapping(
        self, subtests: pytest.Subtests
    ) -> None:
        expected = {
            "release": "1.2.3",
            "serving_payload_sha256": "a" * 64,
            "release_receipt_sha256": "b" * 64,
            "manifest_sha256": "c" * 64,
        }
        runtime = {
            "release": "1.2.3",
            "serving_payload_sha256": "a" * 64,
            "release_receipt_sha256": "b" * 64,
            "payload_manifest_sha256": "c" * 64,
        }

        assert identity.runtime_payload_matches(runtime, expected)
        for field in runtime:
            with subtests.test(field=field):
                assert not identity.runtime_payload_matches(
                    {**runtime, field: "different"}, expected
                )

    def test_committed_identity_rejects_runtime_and_manifest_drift(
        self,
        subtests: pytest.Subtests,
        *,
        mocker: MockerFixture,
        tmp_path_factory: pytest.TempPathFactory,
    ) -> None:
        ctx = install_context(tmp_path_factory.mktemp("case"))
        install_payload(ctx, "1.2.3", mocker=mocker)

        committed = identity.committed_payload(Path(ctx.executable))

        assert committed is not None
        assert committed.release == "1.2.3"
        assert (
            committed.handoff()["manifest_sha256"]
            == hashlib.sha256(Path(projection.payload_manifest_path(ctx)).read_bytes()).hexdigest()
        )

        executable = Path(ctx.executable)
        original = executable.read_bytes()
        executable.write_bytes(original + b"tampered")
        assert identity.committed_payload(executable) is None

        executable.write_bytes(original)
        manifest_path = Path(projection.payload_manifest_path(ctx))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        mutations = (
            lambda value: value.__setitem__("schema_version", 1),
            lambda value: value.__setitem__("files", []),
            lambda value: value["files"].pop(inventory.EXECUTABLE),
            lambda value: value["serving_files"].pop(inventory.EXECUTABLE),
            lambda value: value["files"].__setitem__(inventory.EXECUTABLE, "0" * 64),
            lambda value: value["serving_files"].__setitem__(inventory.EXECUTABLE, "0" * 64),
            lambda value: value.__setitem__("release_receipt_sha256", "invalid"),
        )
        for mutate in mutations:
            with subtests.test(mutate=mutate):
                broken = json.loads(json.dumps(manifest))
                mutate(broken)
                manifest_path.write_text(json.dumps(broken), encoding="utf-8")
                assert identity.committed_payload(executable) is None
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        assert (
            identity.committed_payload(Path(ctx.payload_dir, inventory.MANIFEST_FILENAME)) is None
        )

    def test_loaded_identity_is_immutable_after_disk_drift(
        self, *, mocker: MockerFixture, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        ctx = install_context(tmp_path_factory.mktemp("case"))
        install_payload(ctx, mocker=mocker)
        loaded = identity.freeze_loaded_payload(Path(ctx.executable))
        assert loaded is not None

        Path(ctx.executable).write_bytes(b"tampered-after-freeze")
        manifest = json.loads(
            Path(projection.payload_manifest_path(ctx)).read_text(encoding="utf-8")
        )

        assert loaded.release == "1.2.3"
        assert loaded.serving_payload_sha256 == manifest["serving_payload_sha256"]
        assert loaded.release_receipt_sha256 == manifest["release_receipt_sha256"]

    def test_selected_payload_executable_follows_one_verified_selector(
        self, *, mocker: MockerFixture, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        ctx = install_context(tmp_path_factory.mktemp("case"))
        transaction = install_payload(ctx, mocker=mocker)
        candidate = transaction.context

        assert identity.selected_payload_executable(Path(candidate.executable)) == Path(
            candidate.executable
        ).resolve(strict=True)

    @pytest.mark.parametrize("location", ["control-root", "unnamed-generation"])
    def test_serving_process_outside_the_generation_store_resolves_no_successor(
        self, location: str, tmp_path: Path, *, mocker: MockerFixture
    ) -> None:
        """A payload that is no generation of a control root has no selector to follow."""
        ctx = install_context(tmp_path)
        install_payload(ctx, mocker=mocker)
        outside = (
            Path(ctx.install_dir)
            if location == "control-root"
            else generation.root(ctx) / "not-a-generation"
        )
        shutil.copytree(ctx.payload_dir, outside, dirs_exist_ok=True)
        loaded = outside / inventory.EXECUTABLE
        assert identity.freeze_loaded_payload(loaded) is not None
        read_selector = mocker.spy(identity, "read_payload_selection")

        with pytest.raises(ValueError, match="outside the payload generation store"):
            identity.selected_payload_executable(loaded)

        read_selector.assert_not_called()

    @pytest.mark.parametrize(
        ("mutation", "message"),
        [
            ("loaded-payload", "loaded payload identity is unavailable"),
            ("missing-selector", "selector is invalid"),
            ("selector-symlink", "selector is invalid"),
            ("selector-schema", "selector is invalid"),
            ("selector-boolean-schema", "selector is invalid"),
            ("selector-float-schema", "selector is invalid"),
            ("selector-noncanonical", "selector is invalid"),
            ("selector-extra-field", "selector is invalid"),
            ("active-generation", "generation identity is invalid"),
            ("missing-executable", "selected payload executable is unavailable"),
            ("invalid-generation", "selected payload identity is invalid"),
        ],
    )
    def test_selected_payload_executable_rejects_unproved_authority(
        self, mutation: str, message: str, tmp_path: Path, *, mocker: MockerFixture
    ) -> None:
        """Selector resolution fails closed at every authority boundary."""
        ctx = install_context(tmp_path)
        transaction = install_payload(ctx, mocker=mocker)
        executable = Path(transaction.context.executable)
        selector = generation.selector_path(ctx)

        if mutation == "loaded-payload":
            executable.write_bytes(b"corrupt")
        elif mutation == "missing-selector":
            selector.unlink()
        elif mutation == "selector-symlink":
            selector.unlink()
            target = tmp_path / "selector-target"
            target.write_bytes(b"{}")
            selector.symlink_to(target)
        elif mutation == "selector-schema":
            selector.write_bytes(
                digest.canonical_json(
                    {"schema_version": 2, "active": "a" * 32, "predecessor": None}
                )
            )
        elif mutation in {"selector-boolean-schema", "selector-float-schema"}:
            selector.write_bytes(
                digest.canonical_json(
                    {
                        "schema_version": mutation == "selector-boolean-schema" or 1.0,
                        "active": "a" * 32,
                        "predecessor": None,
                    }
                )
            )
        elif mutation == "selector-noncanonical":
            selector.write_text(
                json.dumps(
                    {"schema_version": 1, "active": "a" * 32, "predecessor": None},
                    indent=2,
                ),
                encoding="utf-8",
            )
        elif mutation == "selector-extra-field":
            selector.write_bytes(
                digest.canonical_json(
                    {
                        "schema_version": 1,
                        "active": "a" * 32,
                        "predecessor": None,
                        "parallel_authority": True,
                    }
                )
            )
        elif mutation == "active-generation":
            selector.write_bytes(
                digest.canonical_json(
                    {"schema_version": 1, "active": "invalid", "predecessor": None}
                )
            )
        elif mutation == "missing-executable":
            selector.write_bytes(
                digest.canonical_json(
                    {"schema_version": 1, "active": "a" * 32, "predecessor": None}
                )
            )
        else:
            mocker.patch.object(identity, "committed_payload", return_value=None)

        with pytest.raises(ValueError, match=message):
            identity.selected_payload_executable(executable)

    def test_loaded_identity_rejects_a_manifest_without_the_product_executable(
        self, *, mocker: MockerFixture, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        ctx = install_context(tmp_path_factory.mktemp("case"))
        install_payload(ctx, mocker=mocker)
        root = Path(ctx.payload_dir)
        manifest_path = Path(projection.payload_manifest_path(ctx))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        other_executable = root / "bin" / "another-executable"
        other_executable.write_bytes(Path(ctx.executable).read_bytes())
        files = {
            "bin/another-executable": hashlib.sha256(other_executable.read_bytes()).hexdigest(),
        }
        manifest["serving_files"] = files
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        assert identity.freeze_loaded_payload(Path(ctx.executable)) is None


def test_loaded_identity_accepts_only_exact_native_projection(subtests: pytest.Subtests) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory, generation.GENERATIONS_DIRNAME, FIXTURE_GENERATION)
        executable = root / inventory.EXECUTABLE
        executable.parent.mkdir(parents=True)
        executable.write_bytes(b"native executable\n")
        files = {
            relative: digest.sha256_file(root / relative)
            for relative in inventory.REQUIRED_RUNTIME_FILES
        }
        manifest = {
            "schema_version": inventory.MANIFEST_SCHEMA_VERSION,
            "release": "1.2.3",
            "files": files,
            "release_receipt_sha256": "a" * 64,
            "serving_files": files,
            "serving_payload_sha256": inventory.validated_serving_payload_sha256(files),
        }
        _write_manifest(root, manifest)
        frozen = identity.freeze_loaded_payload(executable)
        assert frozen is not None
        wrong_executable = root / "other"
        wrong_executable.write_bytes(b"other")
        cases = (
            ("wrong executable", None, wrong_executable),
            ("non-object files", {"serving_files": []}, executable),
            ("non-string digest", {"serving_files": {inventory.EXECUTABLE: 1}}, executable),
            (
                "foreign member",
                {"serving_files": {**files, "LICENSE": files[inventory.EXECUTABLE]}},
                executable,
            ),
            (
                "wrong digest",
                {"serving_files": {**files, inventory.EXECUTABLE: "0" * 64}},
                executable,
            ),
            ("wrong aggregate", {"serving_payload_sha256": "0" * 64}, executable),
            ("bad receipt", {"release_receipt_sha256": "bad"}, executable),
            ("missing release", {"release": ""}, executable),
        )
        for name, changes, candidate in cases:
            with subtests.test(name=name):
                if changes is not None:
                    _write_manifest(root, {**manifest, **changes})
                assert identity.freeze_loaded_payload(candidate) is None
                _write_manifest(root, manifest)
        _write_manifest(root, [])
        assert identity.freeze_loaded_payload(executable) is None
        _write_manifest(root, manifest)
        assert identity.freeze_loaded_payload(executable) is not None


def test_digest_encoding_failures_are_named_invalid_inputs() -> None:
    with pytest.raises(digest.PayloadDigestError):
        digest.canonical_json({"path": "\ud800"})
    with pytest.raises(digest.PayloadDigestError):
        digest.aggregate_file_digests_sha256({"\ud800": "a" * 64})


def _write_manifest(root: Path, manifest: object) -> None:
    (root / inventory.MANIFEST_FILENAME).write_text(json.dumps(manifest))
