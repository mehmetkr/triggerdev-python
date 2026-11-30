"""Tests for async Tasks resource."""

from __future__ import annotations

import json

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.tasks import BatchTriggerTaskResponse, TriggerTaskResponse


class TestAsyncTasksTrigger:
    @respx.mock
    async def test_trigger_basic(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/tasks/my-task/trigger").mock(
            return_value=httpx2.Response(200, json={"id": "run_1234"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.tasks.trigger("my-task", payload={"message": "hello"})
        assert isinstance(result, TriggerTaskResponse)
        assert result.id == "run_1234"
        assert route.called
        body = json.loads(route.calls[0].request.read())
        assert body["payload"] == {"message": "hello"}

    @respx.mock
    async def test_trigger_with_options(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/tasks/my-task/trigger").mock(
            return_value=httpx2.Response(200, json={"id": "run_5678"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.tasks.trigger(
                "my-task",
                payload={"data": 1},
                context={"user": "u1"},
            )
        assert result.id == "run_5678"
        body = json.loads(route.calls[0].request.read())
        assert body["payload"] == {"data": 1}
        assert body["context"] == {"user": "u1"}

    @respx.mock
    async def test_trigger_empty_payload(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/tasks/my-task/trigger").mock(
            return_value=httpx2.Response(200, json={"id": "run_0"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.tasks.trigger("my-task")
        assert result.id == "run_0"


class TestAsyncTasksBatchTrigger:
    @respx.mock
    async def test_batch_trigger(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/tasks/my-task/batch").mock(
            return_value=httpx2.Response(
                200,
                json={"batchId": "batch_1", "runs": ["run_1", "run_2"]},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.tasks.batch_trigger(
                "my-task",
                items=[{"payload": {"n": 1}}, {"payload": {"n": 2}}],
            )
        assert isinstance(result, BatchTriggerTaskResponse)
        assert result.batch_id == "batch_1"
        assert result.runs == ["run_1", "run_2"]
        assert route.called


class TestAsyncTasksBatchTriggerMulti:
    @respx.mock
    async def test_batch_trigger_multi(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/tasks/batch").mock(
            return_value=httpx2.Response(
                200,
                json={"batchId": "batch_2", "runs": ["run_a", "run_b"]},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.tasks.batch_trigger_multi(
                items=[
                    {"task": "task-a", "payload": {"n": 1}},
                    {"task": "task-b", "payload": {"n": 2}},
                ],
            )
        assert result.batch_id == "batch_2"
        assert result.runs == ["run_a", "run_b"]
        assert route.called
