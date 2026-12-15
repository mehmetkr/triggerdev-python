"""Bulk actions resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.bulk_actions import (
    AbortBulkActionResponse,
    BulkActionObject,
    CancelByFilterBody,
    CancelByRunIdsBody,
    CreateBulkActionResponse,
    ListBulkActionsResult,
    ReplayByFilterBody,
    ReplayByRunIdsBody,
)

_List = list


class BulkActions(SyncAPIResource):
    """Methods for managing bulk actions."""

    def list(
        self,
        *,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[BulkActionObject]:
        """List bulk actions with optional pagination.

        Args:
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of bulk action objects.
        """
        params: dict[str, Any] = {}
        if page_size is not None:
            params["page[size]"] = page_size
        if cursor_after is not None:
            params["page[after]"] = cursor_after
        if cursor_before is not None:
            params["page[before]"] = cursor_before
        result = self._request(
            "GET",
            "/api/v1/bulk-actions",
            cast_to=ListBulkActionsResult,
            params=params or None,
            timeout=timeout,
        )
        return SyncCursorPage[BulkActionObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list(page_size=page_size, cursor_after=cursor),
        )

    def create(
        self,
        body: CancelByFilterBody | CancelByRunIdsBody | ReplayByFilterBody | ReplayByRunIdsBody,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateBulkActionResponse:
        """Create a bulk action (cancel or replay).

        Args:
            body: The bulk action request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created bulk action response.
        """
        return self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
            timeout=timeout,
        )

    def retrieve(
        self,
        bulk_action_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BulkActionObject:
        """Retrieve a bulk action by ID.

        Args:
            bulk_action_id: The bulk action identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The bulk action object.
        """
        return self._request(
            "GET",
            f"/api/v1/bulk-actions/{quote(bulk_action_id)}",
            cast_to=BulkActionObject,
            timeout=timeout,
        )

    def abort(
        self,
        bulk_action_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AbortBulkActionResponse:
        """Abort a running bulk action.

        Args:
            bulk_action_id: The bulk action identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The abort response.
        """
        return self._request(
            "POST",
            f"/api/v1/bulk-actions/{quote(bulk_action_id)}/abort",
            cast_to=AbortBulkActionResponse,
            timeout=timeout,
        )


class AsyncBulkActions(AsyncAPIResource):
    """Async methods for managing bulk actions."""

    async def list(
        self,
        *,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[BulkActionObject]:
        """List bulk actions with optional pagination.

        Args:
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of bulk action objects.
        """
        params: dict[str, Any] = {}
        if page_size is not None:
            params["page[size]"] = page_size
        if cursor_after is not None:
            params["page[after]"] = cursor_after
        if cursor_before is not None:
            params["page[before]"] = cursor_before
        result = await self._request(
            "GET",
            "/api/v1/bulk-actions",
            cast_to=ListBulkActionsResult,
            params=params or None,
            timeout=timeout,
        )
        return AsyncCursorPage[BulkActionObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list(page_size=page_size, cursor_after=cursor),
        )

    async def create(
        self,
        body: CancelByFilterBody | CancelByRunIdsBody | ReplayByFilterBody | ReplayByRunIdsBody,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateBulkActionResponse:
        """Create a bulk action (cancel or replay).

        Args:
            body: The bulk action request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created bulk action response.
        """
        return await self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
            timeout=timeout,
        )

    async def retrieve(
        self,
        bulk_action_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BulkActionObject:
        """Retrieve a bulk action by ID.

        Args:
            bulk_action_id: The bulk action identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The bulk action object.
        """
        return await self._request(
            "GET",
            f"/api/v1/bulk-actions/{quote(bulk_action_id)}",
            cast_to=BulkActionObject,
            timeout=timeout,
        )

    async def abort(
        self,
        bulk_action_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AbortBulkActionResponse:
        """Abort a running bulk action.

        Args:
            bulk_action_id: The bulk action identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The abort response.
        """
        return await self._request(
            "POST",
            f"/api/v1/bulk-actions/{quote(bulk_action_id)}/abort",
            cast_to=AbortBulkActionResponse,
            timeout=timeout,
        )
