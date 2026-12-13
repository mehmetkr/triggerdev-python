"""Tests for the Queues resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import httpx2
import respx

from triggerdev._pagination import SyncOffsetPage
from triggerdev.types.queues import QueueObject

if TYPE_CHECKING:
    from triggerdev import Client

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


class TestQueuesList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [QUEUE_JSON],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        result = client.queues.list()
        assert isinstance(result, SyncOffsetPage)
        assert len(result.data) == 1
        assert result.data[0].id == "queue_1234"
        assert result.data[0].name == "my-queue"
        assert route.called

    @respx.mock
    def test_list_with_pagination(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.queues.list(page=2, per_page=10)
        url = str(route.calls[0].request.url)
        assert "page=2" in url
        assert "perPage=10" in url

    @respx.mock
    def test_list_empty(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/queues").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [], "pagination": {"currentPage": 1, "totalPages": 0, "count": 0}},
            )
        )
        result = client.queues.list()
        assert result.data == []


class TestQueuesRetrieve:
    @respx.mock
    def test_retrieve_by_id(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues/queue_1234").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        result = client.queues.retrieve("queue_1234")
        assert isinstance(result, QueueObject)
        assert result.id == "queue_1234"
        assert route.called

    @respx.mock
    def test_retrieve_with_type(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues/my-task-id").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.retrieve("my-task-id", queue_type="task")
        url = str(route.calls[0].request.url)
        assert "type=task" in url

    @respx.mock
    def test_retrieve_url_encodes_path(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/queues/queue%2Fspecial").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.retrieve("queue/special")
        assert route.called


class TestQueuesPause:
    @respx.mock
    def test_pause(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/pause").mock(
            return_value=httpx2.Response(200, json={**QUEUE_JSON, "paused": True})
        )
        result = client.queues.pause("queue_1234", action="pause")
        assert isinstance(result, QueueObject)
        assert result.paused is True
        assert route.called

    @respx.mock
    def test_resume(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/pause").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        result = client.queues.pause("queue_1234", action="resume")
        assert isinstance(result, QueueObject)
        assert route.called

    @respx.mock
    def test_pause_with_type(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/pause").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.pause("my-task-id", action="pause", queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["action"] == "pause"
        assert parsed["type"] == "task"

    @respx.mock
    def test_pause_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue%2Fspecial/pause").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.pause("queue/special", action="pause")
        assert route.called


class TestQueuesOverrideConcurrency:
    @respx.mock
    def test_override(self, client: Client) -> None:
        overridden_json = {
            **QUEUE_JSON,
            "concurrencyLimit": 20,
            "concurrency": {
                "current": 3,
                "base": 10,
                "override": 20,
                "overriddenAt": "2024-01-01T00:00:00Z",
                "overriddenBy": "user_1234",
            },
        }
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/concurrency/override").mock(
            return_value=httpx2.Response(200, json=overridden_json)
        )
        result = client.queues.override_concurrency("queue_1234", concurrency_limit=20)
        assert isinstance(result, QueueObject)
        assert result.concurrency_limit == 20
        assert route.called

    @respx.mock
    def test_override_with_type(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/concurrency/override").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.override_concurrency("my-task-id", concurrency_limit=5, queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyLimit"] == 5
        assert parsed["type"] == "task"

    @respx.mock
    def test_override_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue%2Fspecial/concurrency/override").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.override_concurrency("queue/special", concurrency_limit=10)
        assert route.called


class TestQueuesResetConcurrency:
    @respx.mock
    def test_reset(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue_1234/concurrency/reset").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        result = client.queues.reset_concurrency("queue_1234")
        assert isinstance(result, QueueObject)
        assert route.called

    @respx.mock
    def test_reset_with_type(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/my-task-id/concurrency/reset").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.reset_concurrency("my-task-id", queue_type="task")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["type"] == "task"

    @respx.mock
    def test_reset_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/queues/queue%2Fspecial/concurrency/reset").mock(
            return_value=httpx2.Response(200, json=QUEUE_JSON)
        )
        client.queues.reset_concurrency("queue/special")
        assert route.called
