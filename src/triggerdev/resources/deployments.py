"""Deployments resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.deployments import (
    DeploymentDetailObject,
    DeploymentListItem,
    DeploymentStatus,
    LatestDeploymentObject,
    ListDeploymentsResult,
    PromoteDeploymentResult,
)


class Deployments(SyncAPIResource):
    """Methods for managing deployments."""

    def list(
        self,
        *,
        page_after: str | None = None,
        page_size: int | None = None,
        status: DeploymentStatus | None = None,
        period: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[DeploymentListItem]:
        """List deployments with optional filters and cursor pagination.

        Args:
            page_after: Cursor for the next page (deployment ID).
            page_size: Number of deployments per page (5-100, default 20).
            status: Filter by deployment status.
            period: Filter by relative time period (e.g. "1d", "7d", "3h").
            from_date: Filter by creation date lower bound (ISO 8601).
            to_date: Filter by creation date upper bound (ISO 8601). Only applied when from_date is set.
            timeout: Override the client-level timeout for this request.

        Returns:
            A cursor page of deployment list items.
        """
        params: dict[str, Any] = {}
        if page_after is not None:
            params["page[after]"] = page_after
        if page_size is not None:
            params["page[size]"] = page_size
        if status is not None:
            params["status"] = status
        if period is not None:
            params["period"] = period
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date
        result = self._request(
            "GET",
            "/api/v1/deployments",
            cast_to=ListDeploymentsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncCursorPage[DeploymentListItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=None,
            make_next=lambda cursor: self.list(
                page_after=cursor,
                page_size=page_size,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
            ),
        )

    def retrieve(
        self,
        deployment_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DeploymentDetailObject:
        """Retrieve a deployment by ID.

        Args:
            deployment_id: The deployment ID.
            timeout: Override the client-level timeout for this request.

        Returns:
            The detailed deployment object.
        """
        return self._request(
            "GET",
            f"/api/v1/deployments/{quote(deployment_id)}",
            cast_to=DeploymentDetailObject,
            timeout=timeout,
        )

    def latest(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> LatestDeploymentObject:
        """Retrieve the latest unmanaged deployment.

        Args:
            timeout: Override the client-level timeout for this request.

        Returns:
            The latest deployment object.
        """
        return self._request(
            "GET",
            "/api/v1/deployments/latest",
            cast_to=LatestDeploymentObject,
            timeout=timeout,
        )

    def promote(
        self,
        version: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> PromoteDeploymentResult:
        """Promote a deployment version to be the current version.

        Args:
            version: The deployment version to promote (e.g. "20250228.1").
            timeout: Override the client-level timeout for this request.

        Returns:
            The promotion result.
        """
        return self._request(
            "POST",
            f"/api/v1/deployments/{quote(version)}/promote",
            cast_to=PromoteDeploymentResult,
            timeout=timeout,
        )


class AsyncDeployments(AsyncAPIResource):
    """Async methods for managing deployments."""

    async def list(
        self,
        *,
        page_after: str | None = None,
        page_size: int | None = None,
        status: DeploymentStatus | None = None,
        period: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[DeploymentListItem]:
        """List deployments with optional filters and cursor pagination.

        Args:
            page_after: Cursor for the next page (deployment ID).
            page_size: Number of deployments per page (5-100, default 20).
            status: Filter by deployment status.
            period: Filter by relative time period (e.g. "1d", "7d", "3h").
            from_date: Filter by creation date lower bound (ISO 8601).
            to_date: Filter by creation date upper bound (ISO 8601). Only applied when from_date is set.
            timeout: Override the client-level timeout for this request.

        Returns:
            A cursor page of deployment list items.
        """
        params: dict[str, Any] = {}
        if page_after is not None:
            params["page[after]"] = page_after
        if page_size is not None:
            params["page[size]"] = page_size
        if status is not None:
            params["status"] = status
        if period is not None:
            params["period"] = period
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date
        result = await self._request(
            "GET",
            "/api/v1/deployments",
            cast_to=ListDeploymentsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncCursorPage[DeploymentListItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=None,
            make_next=lambda cursor: self.list(
                page_after=cursor,
                page_size=page_size,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
            ),
        )

    async def retrieve(
        self,
        deployment_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> DeploymentDetailObject:
        """Retrieve a deployment by ID.

        Args:
            deployment_id: The deployment ID.
            timeout: Override the client-level timeout for this request.

        Returns:
            The detailed deployment object.
        """
        return await self._request(
            "GET",
            f"/api/v1/deployments/{quote(deployment_id)}",
            cast_to=DeploymentDetailObject,
            timeout=timeout,
        )

    async def latest(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> LatestDeploymentObject:
        """Retrieve the latest unmanaged deployment.

        Args:
            timeout: Override the client-level timeout for this request.

        Returns:
            The latest deployment object.
        """
        return await self._request(
            "GET",
            "/api/v1/deployments/latest",
            cast_to=LatestDeploymentObject,
            timeout=timeout,
        )

    async def promote(
        self,
        version: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> PromoteDeploymentResult:
        """Promote a deployment version to be the current version.

        Args:
            version: The deployment version to promote (e.g. "20250228.1").
            timeout: Override the client-level timeout for this request.

        Returns:
            The promotion result.
        """
        return await self._request(
            "POST",
            f"/api/v1/deployments/{quote(version)}/promote",
            cast_to=PromoteDeploymentResult,
            timeout=timeout,
        )
