"""Integration tests against a live Trigger.dev API.

Run with: pytest -m integration -v
Requires: TRIGGER_SECRET_KEY set in environment or .env file.
"""

from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING

import pytest
from dotenv import load_dotenv

from triggerdev import Client

if TYPE_CHECKING:
    from collections.abc import Generator
from triggerdev.types.errors import ErrorObject, ListErrorsResult
from triggerdev.types.runs import ListRunsResult, RetrieveRunResponse, RunResultResponse
from triggerdev.types.schedules import GetTimezonesResult, ListSchedulesResult
from triggerdev.types.sessions import ListSessionsResult, SessionObject
from triggerdev.types.tasks import TriggerTaskResponse

load_dotenv()

pytestmark = pytest.mark.integration

_HAS_KEY = bool(os.environ.get("TRIGGER_SECRET_KEY"))
skip_no_key = pytest.mark.skipif(not _HAS_KEY, reason="TRIGGER_SECRET_KEY not set")


@pytest.fixture(scope="module")
def live_client() -> Generator[Client]:
    client = Client()
    yield client
    client.close()


@pytest.fixture(scope="module")
def triggered_run_id(live_client: Client) -> str:
    """Trigger hello-world and return the run ID."""
    resp = live_client.tasks.trigger("hello-world", payload={"integration_test": True})
    assert isinstance(resp, TriggerTaskResponse)
    assert resp.id
    return resp.id


@skip_no_key
class TestSchedulesReadOnly:
    def test_timezones(self, live_client: Client) -> None:
        result = live_client.schedules.timezones()
        assert isinstance(result, GetTimezonesResult)
        assert result.timezones is not None
        assert len(result.timezones) > 0
        assert "America/New_York" in result.timezones

    def test_list(self, live_client: Client) -> None:
        result = live_client.schedules.list()
        assert isinstance(result, ListSchedulesResult)
        assert hasattr(result, "data")


@skip_no_key
class TestRunsReadOnly:
    def test_list(self, live_client: Client) -> None:
        result = live_client.runs.list(status=["COMPLETED"])
        assert isinstance(result, ListRunsResult)
        assert hasattr(result, "data")


@skip_no_key
class TestTasksTriggerCycle:
    def test_trigger(self, triggered_run_id: str) -> None:
        assert triggered_run_id.startswith("run_")

    def test_retrieve(self, live_client: Client, triggered_run_id: str) -> None:
        result = live_client.runs.retrieve(triggered_run_id)
        assert isinstance(result, RetrieveRunResponse)
        assert result.id == triggered_run_id
        assert result.status is not None

    def test_result_after_completion(self, live_client: Client, triggered_run_id: str) -> None:
        for _ in range(10):
            run = live_client.runs.retrieve(triggered_run_id)
            if run.status == "COMPLETED":
                break
            if run.status in ("FAILED", "CANCELED", "CRASHED", "SYSTEM_FAILURE"):
                pytest.fail(f"Run ended with status: {run.status}")
            time.sleep(3)
        else:
            pytest.fail(f"Run did not complete within 30s, last status: {run.status}")

        result = live_client.runs.result(triggered_run_id)
        assert isinstance(result, RunResultResponse)
        assert result.ok is True
        assert result.id == triggered_run_id


@skip_no_key
class TestRunsListFiltered:
    def test_list_with_task_filter(self, live_client: Client) -> None:
        result = live_client.runs.list(
            status=["COMPLETED"],
            task_identifier=["hello-world"],
            page_size=5,
        )
        assert isinstance(result, ListRunsResult)
        for run in result.data:
            assert run.task_identifier == "hello-world"
            assert run.status == "COMPLETED"


@skip_no_key
class TestErrorsReadOnly:
    def test_list(self, live_client: Client) -> None:
        result = live_client.errors.list()
        assert isinstance(result, ListErrorsResult)
        for item in result.data:
            assert isinstance(item, ErrorObject)


@skip_no_key
class TestSessionsReadOnly:
    def test_list(self, live_client: Client) -> None:
        result = live_client.sessions.list()
        assert isinstance(result, ListSessionsResult)
        for item in result.data:
            assert isinstance(item, SessionObject)
