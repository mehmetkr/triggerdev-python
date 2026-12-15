"""Async tests for the Dashboards resource."""

from __future__ import annotations

import json
from typing import Any

import httpx2
import respx

from triggerdev.types.dashboards import (
    AddDashboardWidgetResponse,
    DashboardObject,
    DeleteDashboardResponse,
    ListDashboardsResult,
)

DASHBOARD_JSON: dict[str, Any] = {
    "id": "dashboard_abc",
    "title": "My Dashboard",
    "description": "A test dashboard",
    "revision": "rev_1",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-02T00:00:00Z",
    "widgets": [],
}

LIST_JSON: dict[str, Any] = {
    "dashboards": [
        {
            "key": "overview",
            "title": "Overview",
            "type": "builtIn",
            "widgets": [],
        }
    ]
}

ADD_WIDGET_JSON: dict[str, Any] = {
    "widgetId": "widget_new",
    "dashboard": DASHBOARD_JSON,
}


class TestAsyncDashboardsList:
    @respx.mock
    async def test_list(self, async_client: Any) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(200, json=LIST_JSON)
        )
        async with async_client as client:
            result = await client.dashboards.list()
        assert isinstance(result, ListDashboardsResult)
        assert route.called


class TestAsyncDashboardsCreate:
    @respx.mock
    async def test_create(self, async_client: Any) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(201, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            result = await client.dashboards.create(title="My Dashboard")
        assert isinstance(result, DashboardObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "My Dashboard"}


class TestAsyncDashboardsRetrieve:
    @respx.mock
    async def test_retrieve(self, async_client: Any) -> None:
        respx.get("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            result = await client.dashboards.retrieve("dashboard_abc")
        assert isinstance(result, DashboardObject)
        assert result.title == "My Dashboard"


class TestAsyncDashboardsUpdate:
    @respx.mock
    async def test_update(self, async_client: Any) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            await client.dashboards.update("dashboard_abc", title="New Title")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "New Title"}


class TestAsyncDashboardsReplace:
    @respx.mock
    async def test_replace(self, async_client: Any) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            await client.dashboards.replace(
                "dashboard_abc",
                widgets=[{"title": "W", "display": {"type": "table"}, "query": "SELECT 1"}],
            )
        parsed = json.loads(route.calls[0].request.content)
        assert len(parsed["widgets"]) == 1


class TestAsyncDashboardsDelete:
    @respx.mock
    async def test_delete(self, async_client: Any) -> None:
        respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json={"id": "dashboard_abc"})
        )
        async with async_client as client:
            result = await client.dashboards.delete("dashboard_abc")
        assert isinstance(result, DeleteDashboardResponse)


class TestAsyncDashboardsAddWidget:
    @respx.mock
    async def test_add_widget(self, async_client: Any) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets").mock(
            return_value=httpx2.Response(201, json=ADD_WIDGET_JSON)
        )
        async with async_client as client:
            result = await client.dashboards.add_widget(
                "dashboard_abc",
                title="W",
                display={"type": "table"},
                query="SELECT 1",
            )
        assert isinstance(result, AddDashboardWidgetResponse)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["title"] == "W"


class TestAsyncDashboardsUpdateWidget:
    @respx.mock
    async def test_update_widget(self, async_client: Any) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            await client.dashboards.update_widget("dashboard_abc", "widget_1", title="Updated")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "Updated"}


class TestAsyncDashboardsDeleteWidget:
    @respx.mock
    async def test_delete_widget(self, async_client: Any) -> None:
        respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        async with async_client as client:
            result = await client.dashboards.delete_widget("dashboard_abc", "widget_1")
        assert isinstance(result, DashboardObject)
