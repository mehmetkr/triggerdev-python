"""Tests for the Dashboards resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import httpx2
import respx

from triggerdev.types.dashboards import (
    AddDashboardWidgetResponse,
    DashboardObject,
    DeleteDashboardResponse,
    ListDashboardsResult,
)

if TYPE_CHECKING:
    from triggerdev import Client

DASHBOARD_JSON: dict[str, Any] = {
    "id": "dashboard_abc",
    "title": "My Dashboard",
    "description": "A test dashboard",
    "revision": "rev_1",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-02T00:00:00Z",
    "widgets": [
        {
            "id": "widget_1",
            "title": "Total runs",
            "query": "SELECT count() FROM runs",
            "display": {"type": "bignumber", "column": "count()", "aggregation": "sum"},
            "position": {"x": 0, "y": 0, "w": 6, "h": 4},
        }
    ],
}

LIST_JSON: dict[str, Any] = {
    "dashboards": [
        {
            "key": "overview",
            "title": "Overview",
            "type": "builtIn",
            "widgets": [{"id": "w1", "title": "Runs", "query": "SELECT 1", "type": "bignumber"}],
        },
        {
            "key": "dashboard_abc",
            "title": "Custom",
            "type": "custom",
            "description": "A custom one",
            "widgets": [],
        },
    ]
}

ADD_WIDGET_JSON: dict[str, Any] = {
    "widgetId": "widget_new",
    "dashboard": DASHBOARD_JSON,
}


class TestDashboardsList:
    @respx.mock
    def test_list(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(200, json=LIST_JSON)
        )
        result = client.dashboards.list()
        assert isinstance(result, ListDashboardsResult)
        assert result.dashboards is not None
        assert len(result.dashboards) == 2
        assert result.dashboards[0].key == "overview"
        assert result.dashboards[0].type == "builtIn"
        assert route.called


class TestDashboardsCreate:
    @respx.mock
    def test_create_minimal(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(201, json=DASHBOARD_JSON)
        )
        result = client.dashboards.create(title="My Dashboard")
        assert isinstance(result, DashboardObject)
        assert result.id == "dashboard_abc"
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "My Dashboard"}

    @respx.mock
    def test_create_with_description(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(201, json=DASHBOARD_JSON)
        )
        client.dashboards.create(title="My Dashboard", description="A test dashboard")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["description"] == "A test dashboard"

    @respx.mock
    def test_create_with_widgets(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards").mock(
            return_value=httpx2.Response(201, json=DASHBOARD_JSON)
        )
        client.dashboards.create(
            title="My Dashboard",
            widgets=[
                {
                    "title": "Total runs",
                    "display": {"type": "bignumber", "column": "count()", "aggregation": "sum"},
                    "query": "SELECT count() FROM runs",
                }
            ],
        )
        parsed = json.loads(route.calls[0].request.content)
        assert len(parsed["widgets"]) == 1
        assert parsed["widgets"][0]["title"] == "Total runs"


class TestDashboardsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        result = client.dashboards.retrieve("dashboard_abc")
        assert isinstance(result, DashboardObject)
        assert result.title == "My Dashboard"
        assert result.revision == "rev_1"
        assert route.called

    @respx.mock
    def test_retrieve_url_encodes(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/dashboards/dash%2Fabc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        client.dashboards.retrieve("dash/abc")
        assert route.called


class TestDashboardsUpdate:
    @respx.mock
    def test_update_title(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        result = client.dashboards.update("dashboard_abc", title="New Title")
        assert isinstance(result, DashboardObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "New Title"}

    @respx.mock
    def test_update_with_revision(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        client.dashboards.update("dashboard_abc", title="New Title", revision="rev_1")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["revision"] == "rev_1"


class TestDashboardsReplace:
    @respx.mock
    def test_replace(self, client: Client) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        result = client.dashboards.replace(
            "dashboard_abc",
            widgets=[
                {
                    "title": "New widget",
                    "display": {"type": "table"},
                    "query": "SELECT * FROM runs",
                }
            ],
        )
        assert isinstance(result, DashboardObject)
        parsed = json.loads(route.calls[0].request.content)
        assert len(parsed["widgets"]) == 1

    @respx.mock
    def test_replace_with_revision(self, client: Client) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        client.dashboards.replace(
            "dashboard_abc",
            widgets=[{"title": "W", "display": {"type": "table"}, "query": "SELECT 1"}],
            revision="rev_1",
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["revision"] == "rev_1"


class TestDashboardsDelete:
    @respx.mock
    def test_delete(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc").mock(
            return_value=httpx2.Response(200, json={"id": "dashboard_abc"})
        )
        result = client.dashboards.delete("dashboard_abc")
        assert isinstance(result, DeleteDashboardResponse)
        assert result.id == "dashboard_abc"
        assert route.called

    @respx.mock
    def test_delete_url_encodes(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dash%2Fabc").mock(
            return_value=httpx2.Response(200, json={"id": "dash/abc"})
        )
        client.dashboards.delete("dash/abc")
        assert route.called


class TestDashboardsAddWidget:
    @respx.mock
    def test_add_widget(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets").mock(
            return_value=httpx2.Response(201, json=ADD_WIDGET_JSON)
        )
        result = client.dashboards.add_widget(
            "dashboard_abc",
            title="Failed runs",
            query="SELECT count() FROM runs WHERE status = 'Failed'",
            display={"type": "bignumber", "column": "count()", "aggregation": "sum"},
        )
        assert isinstance(result, AddDashboardWidgetResponse)
        assert result.widget_id == "widget_new"
        assert result.dashboard is not None
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["title"] == "Failed runs"
        assert parsed["display"]["type"] == "bignumber"

    @respx.mock
    def test_add_widget_with_position_and_revision(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets").mock(
            return_value=httpx2.Response(201, json=ADD_WIDGET_JSON)
        )
        client.dashboards.add_widget(
            "dashboard_abc",
            title="W",
            display={"type": "table"},
            query="SELECT 1",
            position={"x": 0, "y": 0, "w": 6, "h": 4},
            revision="rev_1",
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["position"] == {"x": 0, "y": 0, "w": 6, "h": 4}
        assert parsed["revision"] == "rev_1"


class TestDashboardsUpdateWidget:
    @respx.mock
    def test_update_widget(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        result = client.dashboards.update_widget("dashboard_abc", "widget_1", title="Updated title")
        assert isinstance(result, DashboardObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"title": "Updated title"}

    @respx.mock
    def test_update_widget_with_position(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        client.dashboards.update_widget(
            "dashboard_abc",
            "widget_1",
            position={"x": 0, "y": 0, "w": 6, "h": 10},
            revision="rev_1",
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["position"] == {"x": 0, "y": 0, "w": 6, "h": 10}
        assert parsed["revision"] == "rev_1"


class TestDashboardsDeleteWidget:
    @respx.mock
    def test_delete_widget(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        result = client.dashboards.delete_widget("dashboard_abc", "widget_1")
        assert isinstance(result, DashboardObject)
        assert route.called

    @respx.mock
    def test_delete_widget_with_revision(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/query/dashboards/dashboard_abc/widgets/widget_1").mock(
            return_value=httpx2.Response(200, json=DASHBOARD_JSON)
        )
        client.dashboards.delete_widget("dashboard_abc", "widget_1", revision="rev_1")
        request = route.calls[0].request
        assert "revision=rev_1" in str(request.url)
