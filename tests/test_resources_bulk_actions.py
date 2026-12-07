"""Tests for the BulkActions resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import httpx2
import respx

from triggerdev._pagination import SyncCursorPage
from triggerdev.types.bulk_actions import (
    AbortBulkActionResponse,
    BulkActionObject,
    CancelByRunIdsBody,
    CreateBulkActionResponse,
)

if TYPE_CHECKING:
    from triggerdev import Client

BULK_ACTION_JSON = {
    "id": "bulk_1234",
    "type": "CANCEL",
    "status": "PENDING",
    "counts": {"total": 10, "success": 0, "failure": 0},
    "createdAt": "2024-01-01T00:00:00Z",
}


class TestBulkActionsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [BULK_ACTION_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        result = client.bulk_actions.list()
        assert isinstance(result, SyncCursorPage)
        assert route.called

    @respx.mock
    def test_list_with_page_size(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.bulk_actions.list(page_size=5)
        url = str(route.calls[0].request.url)
        assert "page%5Bsize%5D" in url or "page[size]" in url


class TestBulkActionsCreate:
    @respx.mock
    def test_create(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        body = CancelByRunIdsBody(action="cancel", run_ids=["run_1", "run_2"])
        result = client.bulk_actions.create(body)
        assert isinstance(result, CreateBulkActionResponse)
        sent = json.loads(route.calls[0].request.read())
        assert sent["action"] == "cancel"
        assert sent["runIds"] == ["run_1", "run_2"]


class TestBulkActionsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/bulk-actions/bulk_1234").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        result = client.bulk_actions.retrieve("bulk_1234")
        assert isinstance(result, BulkActionObject)
        assert result.id == "bulk_1234"


class TestBulkActionsAbort:
    @respx.mock
    def test_abort(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/bulk-actions/bulk_1234/abort").mock(
            return_value=httpx2.Response(200, json={"id": "bulk_1234"})
        )
        result = client.bulk_actions.abort("bulk_1234")
        assert isinstance(result, AbortBulkActionResponse)
        assert route.called
