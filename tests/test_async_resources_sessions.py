"""Tests for async Sessions resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.sessions import (
    CreatedSessionResponseBody,
    CreateSessionRequestBody,
    ListSessionsResult,
    SessionObject,
    SessionTriggerConfig,
    UpdateSessionRequestBody,
)

SESSION_JSON: dict[str, Any] = {
    "id": "session_1234",
    "type": "SEQUENCE",
    "taskIdentifier": "my-task",
    "tags": ["tag1"],
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
}

CREATED_SESSION_JSON: dict[str, Any] = {
    **SESSION_JSON,
    "runId": "run_abc",
    "publicAccessToken": "tr_pat_test",
    "isCached": False,
}


class TestAsyncSessionsCreate:
    @respx.mock
    async def test_create(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(200, json=CREATED_SESSION_JSON)
        )
        body = CreateSessionRequestBody(
            type="SEQUENCE",
            task_identifier="my-task",
            trigger_config=SessionTriggerConfig(base_payload={}),
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.sessions.create(body=body)
        assert isinstance(result, CreatedSessionResponseBody)
        assert result.id == "session_1234"
        assert route.called


class TestAsyncSessionsList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [SESSION_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.sessions.list()
        assert isinstance(result, ListSessionsResult)
        assert result.data is not None
        assert len(result.data) == 1
        assert result.data[0].id == "session_1234"
        assert route.called


class TestAsyncSessionsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/sessions/session_1234").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.sessions.retrieve("session_1234")
        assert isinstance(result, SessionObject)
        assert result.id == "session_1234"


class TestAsyncSessionsUpdate:
    @respx.mock
    async def test_update(self) -> None:
        respx.patch("https://api.trigger.dev/api/v1/sessions/session_1234").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        body = UpdateSessionRequestBody(tags=["tag1", "tag2"])
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.sessions.update("session_1234", body=body)
        assert isinstance(result, SessionObject)


class TestAsyncSessionsClose:
    @respx.mock
    async def test_close(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/sessions/session_1234/close").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.sessions.close("session_1234")
        assert isinstance(result, SessionObject)
