"""Bulk actions resource client."""

from __future__ import annotations

from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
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
    ) -> SyncCursorPage[BulkActionObject]:
        """List bulk actions

        Args:
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.

        Returns:
            A page of bulk action objects. Use ``auto_paging_iter()`` to
            iterate across all pages automatically.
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
    ) -> CreateBulkActionResponse:
        """Create a bulk action (cancel or replay runs in bulk)

        Args:
            body: The bulk action request body. Use one of
                ``CancelByFilterBody``, ``CancelByRunIdsBody``,
                ``ReplayByFilterBody``, or ``ReplayByRunIdsBody``.

        Returns:
            The created bulk action response with its ID.
        """
        return self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    def retrieve(self, bulk_action_id: str) -> BulkActionObject:
        """Retrieve a bulk action by ID

        Args:
            bulk_action_id: The bulk action identifier.

        Returns:
            The bulk action object with status and progress.
        """
        return self._request(
            "GET",
            f"/api/v1/bulk-actions/{bulk_action_id}",
            cast_to=BulkActionObject,
        )

    def abort(self, bulk_action_id: str) -> AbortBulkActionResponse:
        """Abort a running bulk action

        Args:
            bulk_action_id: The bulk action identifier.

        Returns:
            The abort response.
        """
        return self._request(
            "POST",
            f"/api/v1/bulk-actions/{bulk_action_id}/abort",
            cast_to=AbortBulkActionResponse,
        )


class AsyncBulkActions(AsyncAPIResource):
    """Async methods for managing bulk actions."""

    async def list(
        self,
        *,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
    ) -> AsyncCursorPage[BulkActionObject]:
        """List bulk actions

        Args:
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.

        Returns:
            A page of bulk action objects. Use ``auto_paging_iter()`` to
            iterate across all pages automatically.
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
    ) -> CreateBulkActionResponse:
        """Create a bulk action (cancel or replay runs in bulk)

        Args:
            body: The bulk action request body. Use one of
                ``CancelByFilterBody``, ``CancelByRunIdsBody``,
                ``ReplayByFilterBody``, or ``ReplayByRunIdsBody``.

        Returns:
            The created bulk action response with its ID.
        """
        return await self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    async def retrieve(self, bulk_action_id: str) -> BulkActionObject:
        """Retrieve a bulk action by ID

        Args:
            bulk_action_id: The bulk action identifier.

        Returns:
            The bulk action object with status and progress.
        """
        return await self._request(
            "GET",
            f"/api/v1/bulk-actions/{bulk_action_id}",
            cast_to=BulkActionObject,
        )

    async def abort(self, bulk_action_id: str) -> AbortBulkActionResponse:
        """Abort a running bulk action

        Args:
            bulk_action_id: The bulk action identifier.

        Returns:
            The abort response.
        """
        return await self._request(
            "POST",
            f"/api/v1/bulk-actions/{bulk_action_id}/abort",
            cast_to=AbortBulkActionResponse,
        )
