"""Tests for async BulkActions resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.bulk_actions import (
    AbortBulkActionResponse,
    BulkActionObject,
    CancelByRunIdsBody,
    CreateBulkActionResponse,
)

BULK_ACTION_JSON: dict[str, Any] = {
    "id": "bulk_1234",
    "type": "CANCEL",
    "status": "PENDING",
    "counts": {"total": 10, "success": 0, "failure": 0},
    "createdAt": "2024-01-01T00:00:00Z",
}


class TestAsyncBulkActionsList:
    @respx.mock
    async def test_list(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [BULK_ACTION_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.bulk_actions.list()
        assert isinstance(result, AsyncCursorPage)
        assert route.called


class TestAsyncBulkActionsCreate:
    @respx.mock
    async def test_create(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        body = CancelByRunIdsBody(action="cancel", run_ids=["run_1", "run_2"])
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.bulk_actions.create(body)
        assert isinstance(result, CreateBulkActionResponse)
        assert route.called


class TestAsyncBulkActionsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/bulk-actions/bulk_1234").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.bulk_actions.retrieve("bulk_1234")
        assert isinstance(result, BulkActionObject)
        assert result.id == "bulk_1234"


class TestAsyncBulkActionsAbort:
    @respx.mock
    async def test_abort(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/bulk-actions/bulk_1234/abort").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.bulk_actions.abort("bulk_1234")
        assert isinstance(result, AbortBulkActionResponse)
        assert route.called
