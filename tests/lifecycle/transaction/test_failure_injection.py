"""Injected lifecycle failures: each one is bounded and recovers exactly.

The injected failures are those that task 12.5 of ``terminal-product-convergence`` left
open: a journal state that no release writes, a failed or interrupted durable write, and a
full disk.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from openai_responses_proxy import errors
from openai_responses_proxy.lifecycle import artifact
from openai_responses_proxy.lifecycle import control
from openai_responses_proxy.lifecycle import install
from openai_responses_proxy.lifecycle import owned_files
from openai_responses_proxy.lifecycle import records
from openai_responses_proxy.lifecycle.transaction import completion
from openai_responses_proxy.serving import digest as payload_digest
from tests.lifecycle.fixtures import healthy_status_dependencies
from tests.lifecycle.fixtures import install_context
from tests.lifecycle.fixtures import install_payload
from tests.lifecycle.fixtures import listing_with_digests
from tests.lifecycle.fixtures import released_artifact
from tests.lifecycle.transaction.fixtures import interrupted_transition

if TYPE_CHECKING:
    from pathlib import Path

    from pytest_mock import MockerFixture

    from openai_responses_proxy.json_value import ReadOnlyJsonObject
    from openai_responses_proxy.lifecycle import context as runtime_context


def test_a_journal_state_that_no_release_writes_is_refused_everywhere_and_preserved(
    tmp_path: Path, *, mocker: MockerFixture, subtests: pytest.Subtests
) -> None:
    ctx = install_context(tmp_path)
    install_payload(ctx, "1.2.3", mocker=mocker)
    records.transaction_root(ctx).mkdir(mode=0o700)
    # A canonical journal of the current schema whose state alone is unknown.
    records.journal_path(ctx).write_bytes(
        payload_digest.canonical_json(
            {
                "schema_version": records.TRANSACTION_JOURNAL_SCHEMA,
                "transaction_id": "6" * 32,
                "version": "1.2.4",
                "receipt_sha256": "7" * 64,
                "fresh": False,
                "state": "committing",
                "files": {},
            }
        )
    )
    healthy_status_dependencies(ctx, mocker=mocker)
    candidate = released_artifact("1.2.4")
    mocker.patch.object(install.artifact, "admit", return_value=candidate)
    mocker.patch.object(
        artifact,
        "claim",
        return_value=(
            candidate.peek_blobs(),
            candidate.version,
            candidate.receipt_sha256,
            candidate.receipt,
            {},
        ),
    )
    before = listing_with_digests(tmp_path)

    with subtests.test(command="status"):
        assert control.status(ctx)["payload_transaction"] == {
            "state": "invalid",
            "detail": "payload transaction journal fields are invalid",
        }
    with (
        subtests.test(command="recover"),
        pytest.raises(errors.RecoveryStateError, match="journal fields are invalid"),
    ):
        control.recover(ctx)
    with (
        subtests.test(command="install"),
        pytest.raises(errors.RecoveryStateError, match="evidence is invalid"),
    ):
        install.install_asset(
            ctx, tmp_path / "release.tar.gz", trust_anchor=tmp_path / "allowed-signers"
        )
    with subtests.test(command="rollback"), pytest.raises(errors.RecoveryRequiredError):
        control.rollback(ctx, to_release="1.2.2")
    with (
        subtests.test(command="reload"),
        pytest.raises(errors.RecoveryStateError, match="evidence is invalid"),
    ):
        control.reload(ctx)

    assert listing_with_digests(tmp_path) == before


def test_every_journal_write_goes_through_the_journal_owner(
    tmp_path: Path, *, mocker: MockerFixture
) -> None:
    ctx = install_context(tmp_path)
    journal = records.journal_path(ctx)
    write_bytes = owned_files.write_bytes
    store_journal = records.store_journal
    written: list[str] = []

    def observe_write(
        target: Path, content: bytes, *, mode: int = 0o644, root: Path | None = None
    ) -> None:
        if target == journal:
            written.append("journal")
        write_bytes(target, content, mode=mode, root=root)

    def observe_store(
        installation: runtime_context.InstallationContext, value: ReadOnlyJsonObject
    ) -> None:
        written.append("owner")
        store_journal(installation, value)

    mocker.patch.object(owned_files, "write_bytes", side_effect=observe_write)
    mocker.patch.object(records, "store_journal", side_effect=observe_store)
    interrupted_transition(
        ctx, mocker=mocker, reached="activated", reverse=True
    ).transaction.rollback()
    completion.purge(ctx)

    assert written
    assert written == ["owner", "journal"] * (len(written) // 2)
