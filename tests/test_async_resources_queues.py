"""Tests for async Queues resource."""

from __future__ import annotations

import json
from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncOffsetPage
from triggerdev.types.queues import QueueObject

QUEUE_JSON: dict[str, Any] = {
    "id": "queue_1234",
    "name": "my-queue",
    "type": "custom",
    "version": "V1",
    "running": 3,
    "queued": 7,
    "paused": False,
    "concurrencyLimit": 10,
    "concurrency": {
        "current": 3,
        "base": 10,
        "override": None,
        "overriddenAt": None,
        "overriddenBy": None,
    },
}


class TestAsyncQueuesList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [QUEUE_JSON],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.queues.list()
        assert isinstance(result, AsyncOffsetPage)
        assert len(result.data) == 1
        assert result.data[0].id == "queue_1234"
        assert route.called

    @respx.mock
    async def test_list_with_pagination(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.queues.list(page=2, per_page=10)
        url = str(route.calls[0].request.url)
        assert "page=2" in url
        assert "perPage=10" in url


class TestAsyncQueuesRetrieve:
    @respx.mock
    async def test_retrieve_by_id(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues/queue_1234").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.queues.retrieve("queue_1234")
        assert isinstance(result, QueueObject)
        assert result.id == "queue_1234"
        assert route.called

    @respx.mock
    async def test_retrieve_with_type(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues/my-task-id").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.queues.retrieve("my-task-id", queue_type="task")
        url = str(route.calls[0].request.url)
        assert "type=task" in url


class TestAsyncQueuesPause:
    @respx.mock
    async def test_pause(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/pause").mock(
            return_value=httpx2.Response(200, json={**QUEUE_JSON, "paused": True})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.queues.pause("queue_1234", action="pause")
        assert isinstance(result, QueueObject)
        assert result.paused is True
        assert route.called

    @respx.mock
    async def test_pause_with_type(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/pause").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.queues.pause("my-task-id", action="pause", queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["action"] == "pause"
        assert parsed["type"] == "task"


class TestAsyncQueuesOverrideConcurrency:
    @respx.mock
    async def test_override(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/concurrency/override").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.queues.override_concurrency("queue_1234", concurrency_limit=20)
        assert isinstance(result, QueueObject)
        assert route.called

    @respx.mock
    async def test_override_with_type(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/concurrency/override").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.queues.override_concurrency("my-task-id", concurrency_limit=5, queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyLimit"] == 5
        assert parsed["type"] == "task"


class TestAsyncQueuesResetConcurrency:
    @respx.mock
    async def test_reset(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/concurrency/reset").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.queues.reset_concurrency("queue_1234")
        assert isinstance(result, QueueObject)
        assert route.called

    @respx.mock
    async def test_reset_with_type(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/concurrency/reset").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.queues.reset_concurrency("my-task-id", queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["type"] == "task"
