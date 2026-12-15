"""Dashboards resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import builtins

    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._url import quote
from triggerdev.types.dashboards import (
    AddDashboardWidgetResponse,
    DashboardObject,
    DeleteDashboardResponse,
    ListDashboardsResult,
)


class Dashboards(SyncAPIResource):
    """Methods for managing dashboards."""

    def list(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ListDashboardsResult:
        """List all dashboards."""
        return self._request(
            "GET",
            "/api/v1/query/dashboards",
            cast_to=ListDashboardsResult,
            timeout=timeout,
        )

    def create(
        self,
        *,
        title: str,
        description: str | None = None,
        widgets: builtins.list[dict[str, Any]] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Create a custom dashboard."""
        body: dict[str, Any] = {"title": title}
        if description is not None:
            body["description"] = description
        if widgets is not None:
            body["widgets"] = widgets
        return self._request(
            "POST",
            "/api/v1/query/dashboards",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    def retrieve(
        self,
        dashboard_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Retrieve a dashboard by ID."""
        return self._request(
            "GET",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            timeout=timeout,
        )

    def update(
        self,
        dashboard_id: str,
        *,
        title: str | None = None,
        description: str | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Update a dashboard's title, description, or both."""
        body: dict[str, Any] = {}
        if title is not None:
            body["title"] = title
        if description is not None:
            body["description"] = description
        if revision is not None:
            body["revision"] = revision
        return self._request(
            "PATCH",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    def replace(
        self,
        dashboard_id: str,
        *,
        widgets: builtins.list[dict[str, Any]],
        title: str | None = None,
        description: str | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Replace a dashboard's widgets entirely."""
        body: dict[str, Any] = {"widgets": widgets}
        if title is not None:
            body["title"] = title
        if description is not None:
            body["description"] = description
        if revision is not None:
            body["revision"] = revision
        return self._request(
            "PUT",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    def delete(
        self,
        dashboard_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DeleteDashboardResponse:
        """Delete a dashboard."""
        return self._request(
            "DELETE",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DeleteDashboardResponse,
            timeout=timeout,
        )

    def add_widget(
        self,
        dashboard_id: str,
        *,
        title: str,
        display: dict[str, Any],
        query: str | None = None,
        fill_gaps: bool | None = None,
        position: dict[str, int] | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AddDashboardWidgetResponse:
        """Add a widget to a dashboard."""
        body: dict[str, Any] = {"title": title, "display": display}
        if query is not None:
            body["query"] = query
        if fill_gaps is not None:
            body["fillGaps"] = fill_gaps
        if position is not None:
            body["position"] = position
        if revision is not None:
            body["revision"] = revision
        return self._request(
            "POST",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets",
            cast_to=AddDashboardWidgetResponse,
            body=body,
            timeout=timeout,
        )

    def update_widget(
        self,
        dashboard_id: str,
        widget_id: str,
        *,
        title: str | None = None,
        query: str | None = None,
        display: dict[str, Any] | None = None,
        fill_gaps: bool | None = None,
        position: dict[str, int] | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Update a widget on a dashboard."""
        body: dict[str, Any] = {}
        if title is not None:
            body["title"] = title
        if query is not None:
            body["query"] = query
        if display is not None:
            body["display"] = display
        if fill_gaps is not None:
            body["fillGaps"] = fill_gaps
        if position is not None:
            body["position"] = position
        if revision is not None:
            body["revision"] = revision
        return self._request(
            "PATCH",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets/{quote(widget_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    def delete_widget(
        self,
        dashboard_id: str,
        widget_id: str,
        *,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Delete a widget from a dashboard."""
        params: dict[str, str] = {}
        if revision is not None:
            params["revision"] = revision
        return self._request(
            "DELETE",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets/{quote(widget_id)}",
            cast_to=DashboardObject,
            params=params or None,
            timeout=timeout,
        )


class AsyncDashboards(AsyncAPIResource):
    """Async methods for managing dashboards."""

    async def list(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ListDashboardsResult:
        """List all dashboards."""
        return await self._request(
            "GET",
            "/api/v1/query/dashboards",
            cast_to=ListDashboardsResult,
            timeout=timeout,
        )

    async def create(
        self,
        *,
        title: str,
        description: str | None = None,
        widgets: builtins.list[dict[str, Any]] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Create a custom dashboard."""
        body: dict[str, Any] = {"title": title}
        if description is not None:
            body["description"] = description
        if widgets is not None:
            body["widgets"] = widgets
        return await self._request(
            "POST",
            "/api/v1/query/dashboards",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    async def retrieve(
        self,
        dashboard_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Retrieve a dashboard by ID."""
        return await self._request(
            "GET",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            timeout=timeout,
        )

    async def update(
        self,
        dashboard_id: str,
        *,
        title: str | None = None,
        description: str | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Update a dashboard's title, description, or both."""
        body: dict[str, Any] = {}
        if title is not None:
            body["title"] = title
        if description is not None:
            body["description"] = description
        if revision is not None:
            body["revision"] = revision
        return await self._request(
            "PATCH",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    async def replace(
        self,
        dashboard_id: str,
        *,
        widgets: builtins.list[dict[str, Any]],
        title: str | None = None,
        description: str | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Replace a dashboard's widgets entirely."""
        body: dict[str, Any] = {"widgets": widgets}
        if title is not None:
            body["title"] = title
        if description is not None:
            body["description"] = description
        if revision is not None:
            body["revision"] = revision
        return await self._request(
            "PUT",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    async def delete(
        self,
        dashboard_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DeleteDashboardResponse:
        """Delete a dashboard."""
        return await self._request(
            "DELETE",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}",
            cast_to=DeleteDashboardResponse,
            timeout=timeout,
        )

    async def add_widget(
        self,
        dashboard_id: str,
        *,
        title: str,
        display: dict[str, Any],
        query: str | None = None,
        fill_gaps: bool | None = None,
        position: dict[str, int] | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AddDashboardWidgetResponse:
        """Add a widget to a dashboard."""
        body: dict[str, Any] = {"title": title, "display": display}
        if query is not None:
            body["query"] = query
        if fill_gaps is not None:
            body["fillGaps"] = fill_gaps
        if position is not None:
            body["position"] = position
        if revision is not None:
            body["revision"] = revision
        return await self._request(
            "POST",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets",
            cast_to=AddDashboardWidgetResponse,
            body=body,
            timeout=timeout,
        )

    async def update_widget(
        self,
        dashboard_id: str,
        widget_id: str,
        *,
        title: str | None = None,
        query: str | None = None,
        display: dict[str, Any] | None = None,
        fill_gaps: bool | None = None,
        position: dict[str, int] | None = None,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Update a widget on a dashboard."""
        body: dict[str, Any] = {}
        if title is not None:
            body["title"] = title
        if query is not None:
            body["query"] = query
        if display is not None:
            body["display"] = display
        if fill_gaps is not None:
            body["fillGaps"] = fill_gaps
        if position is not None:
            body["position"] = position
        if revision is not None:
            body["revision"] = revision
        return await self._request(
            "PATCH",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets/{quote(widget_id)}",
            cast_to=DashboardObject,
            body=body,
            timeout=timeout,
        )

    async def delete_widget(
        self,
        dashboard_id: str,
        widget_id: str,
        *,
        revision: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DashboardObject:
        """Delete a widget from a dashboard."""
        params: dict[str, str] = {}
        if revision is not None:
            params["revision"] = revision
        return await self._request(
            "DELETE",
            f"/api/v1/query/dashboards/{quote(dashboard_id)}/widgets/{quote(widget_id)}",
            cast_to=DashboardObject,
            params=params or None,
            timeout=timeout,
        )
