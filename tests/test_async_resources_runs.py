"""Tests for async Runs resource."""

from __future__ import annotations

from typing import Any

import httpx2
import pytest
import respx

from triggerdev import AsyncClient
from triggerdev._exceptions import PollingTimeoutError
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.runs import RetrieveRunResponse

RETRIEVE_RUN_RESPONSE: dict[str, Any] = {
    "id": "run_1234",
    "status": "COMPLETED",
    "taskIdentifier": "my-task",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:01:00Z",
    "isTest": False,
    "attempts": [
        {
            "id": "attempt_1",
            "status": "COMPLETED",
            "createdAt": "2024-01-01T00:00:00Z",
            "updatedAt": "2024-01-01T00:01:00Z",
        }
    ],
}


class TestAsyncRunsList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "run_1",
                            "status": "COMPLETED",
                            "taskIdentifier": "t1",
                            "env": {"id": "env_1", "name": "dev"},
                            "isTest": False,
                            "createdAt": "2024-01-01T00:00:00Z",
                            "updatedAt": "2024-01-01T00:01:00Z",
                        }
                    ],
                    "pagination": {"next": "run_2"},
                },
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.list()
        assert isinstance(result, AsyncCursorPage)
        assert len(result.data) == 1
        assert result.data[0].id == "run_1"
        assert route.called

    @respx.mock
    async def test_list_with_filters(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(200, json={"data": []})
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.runs.list(status=["COMPLETED"], page_size=10)
        assert route.called
        url = str(route.calls[0].request.url)
        assert "filter%5Bstatus%5D=COMPLETED" in url or "filter[status]=COMPLETED" in url


class TestAsyncRunsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(
            return_value=httpx2.Response(200, json=RETRIEVE_RUN_RESPONSE)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.retrieve("run_1234")
        assert isinstance(result, RetrieveRunResponse)
        assert result.id == "run_1234"
        assert result.status == "COMPLETED"


class TestAsyncRunsResult:
    @respx.mock
    async def test_result(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs/run_1234/result").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "ok": True,
                    "id": "run_1234",
                    "output": '{"result": 42}',
                    "outputType": "application/json",
                    "taskIdentifier": "my-task",
                    "usage": {"durationMs": 150},
                },
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.result("run_1234")
        assert result.ok is True
        assert result.id == "run_1234"
        assert result.output == '{"result": 42}'


class TestAsyncRunsEvents:
    @respx.mock
    async def test_events(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs/run_1234/events").mock(
            return_value=httpx2.Response(200, json={"events": []})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.events("run_1234")
        assert result == {"events": []}


class TestAsyncRunsTrace:
    @respx.mock
    async def test_trace(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs/run_1234/trace").mock(
            return_value=httpx2.Response(200, json={"spans": []})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.trace("run_1234")
        assert result == {"spans": []}

    @respx.mock
    async def test_trace_paged(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs/run_1234/trace").mock(
            return_value=httpx2.Response(200, json={"spans": [], "next": "cursor_abc"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.trace_paged("run_1234", page_size=10)
        assert result == {"spans": [], "next": "cursor_abc"}


class TestAsyncRunsReplay:
    @respx.mock
    async def test_replay(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/runs/run_1234/replay").mock(
            return_value=httpx2.Response(200, json={"id": "run_5678"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.replay("run_1234")
        assert result.id == "run_5678"


class TestAsyncRunsCancel:
    @respx.mock
    async def test_cancel(self) -> None:
        respx.post("https://api.trigger.dev/api/v2/runs/run_1234/cancel").mock(
            return_value=httpx2.Response(200, json={"id": "run_1234"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.cancel("run_1234")
        assert result.id == "run_1234"


class TestAsyncRunsReschedule:
    @respx.mock
    async def test_reschedule(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/runs/run_1234/reschedule").mock(
            return_value=httpx2.Response(200, json=RETRIEVE_RUN_RESPONSE)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.reschedule("run_1234", delay="1h")
        assert isinstance(result, RetrieveRunResponse)
        assert result.id == "run_1234"


class TestAsyncRunsUpdateMetadata:
    @respx.mock
    async def test_update_metadata(self) -> None:
        respx.put("https://api.trigger.dev/api/v1/runs/run_1234/metadata").mock(
            return_value=httpx2.Response(200, json={"metadata": {"key": "val"}})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.update_metadata("run_1234", metadata={"key": "val"})
        assert result.metadata == {"key": "val"}


class TestAsyncRunsAddTags:
    @respx.mock
    async def test_add_tags(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/runs/run_1234/tags").mock(
            return_value=httpx2.Response(200, json={"message": "Successfully set 2 new tags."})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.add_tags("run_1234", tags=["tag1", "tag2"])
        assert "Successfully" in result.message


def _run_response(status: str) -> dict[str, Any]:
    return {
        "id": "run_1234",
        "status": status,
        "taskIdentifier": "my-task",
        "createdAt": "2024-01-01T00:00:00Z",
        "updatedAt": "2024-01-01T00:01:00Z",
        "isTest": False,
        "attempts": [],
    }


class TestAsyncRunsPoll:
    @respx.mock
    async def test_returns_immediately_on_terminal_status(self) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(
            return_value=httpx2.Response(200, json=_run_response("COMPLETED"))
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.poll("run_1234")
        assert isinstance(result, RetrieveRunResponse)
        assert result.status == "COMPLETED"

    @respx.mock
    async def test_polls_until_terminal(self) -> None:
        responses = [
            httpx2.Response(200, json=_run_response("EXECUTING")),
            httpx2.Response(200, json=_run_response("COMPLETED")),
        ]
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(side_effect=responses)
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.runs.poll("run_1234", interval=0.01)
        assert result.status == "COMPLETED"

    @respx.mock
    async def test_raises_on_timeout(self) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(
            return_value=httpx2.Response(200, json=_run_response("QUEUED"))
        )
        with pytest.raises(PollingTimeoutError) as exc_info:
            async with AsyncClient(api_key="sk_test") as client:
                await client.runs.poll("run_1234", interval=0.01, poll_timeout=0.05)
        assert exc_info.value.run_id == "run_1234"
        assert exc_info.value.status == "QUEUED"
