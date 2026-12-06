"""Tests for async Errors resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.errors import ErrorObject

ERROR_JSON: dict[str, Any] = {
    "id": "err_1234",
    "fingerprint": "fp_abc123",
    "taskIdentifier": "my-task",
    "errorType": "TaskError",
    "errorMessage": "Task failed",
    "status": "unresolved",
    "count": 1,
    "firstSeen": "2024-01-01T00:00:00Z",
    "lastSeen": "2024-01-01T00:00:00Z",
    "affectedVersions": ["1.0.0"],
}


class TestAsyncErrorsList:
    @respx.mock
    async def test_list(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/errors").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [ERROR_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.errors.list()
        assert isinstance(result, AsyncCursorPage)
        assert route.called


class TestAsyncErrorsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/errors/err_1234").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.errors.retrieve("err_1234")
        assert isinstance(result, ErrorObject)
        assert result.id == "err_1234"


class TestAsyncErrorsResolve:
    @respx.mock
    async def test_resolve(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/errors/err_1234/resolve").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.errors.resolve("err_1234")
        assert isinstance(result, ErrorObject)


class TestAsyncErrorsIgnore:
    @respx.mock
    async def test_ignore(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/errors/err_1234/ignore").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.errors.ignore("err_1234")
        assert isinstance(result, ErrorObject)


class TestAsyncErrorsUnresolve:
    @respx.mock
    async def test_unresolve(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/errors/err_1234/unresolve").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.errors.unresolve("err_1234")
        assert isinstance(result, ErrorObject)
