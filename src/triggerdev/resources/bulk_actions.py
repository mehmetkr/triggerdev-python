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
        next_cursor = result.pagination.next
        prev_cursor = result.pagination.previous

        def fetch_next() -> SyncCursorPage[BulkActionObject]:
            return self.list(
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return SyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    def create(
        self,
        body: CancelByFilterBody | CancelByRunIdsBody | ReplayByFilterBody | ReplayByRunIdsBody,
    ) -> CreateBulkActionResponse:
        return self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    def retrieve(self, bulk_action_id: str) -> BulkActionObject:
        return self._request(
            "GET",
            f"/api/v1/bulk-actions/{bulk_action_id}",
            cast_to=BulkActionObject,
        )

    def abort(self, bulk_action_id: str) -> AbortBulkActionResponse:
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
        next_cursor = result.pagination.next
        prev_cursor = result.pagination.previous

        async def fetch_next() -> AsyncCursorPage[BulkActionObject]:
            return await self.list(
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return AsyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    async def create(
        self,
        body: CancelByFilterBody | CancelByRunIdsBody | ReplayByFilterBody | ReplayByRunIdsBody,
    ) -> CreateBulkActionResponse:
        return await self._request(
            "POST",
            "/api/v1/bulk-actions",
            cast_to=CreateBulkActionResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    async def retrieve(self, bulk_action_id: str) -> BulkActionObject:
        return await self._request(
            "GET",
            f"/api/v1/bulk-actions/{bulk_action_id}",
            cast_to=BulkActionObject,
        )

    async def abort(self, bulk_action_id: str) -> AbortBulkActionResponse:
        return await self._request(
            "POST",
            f"/api/v1/bulk-actions/{bulk_action_id}/abort",
            cast_to=AbortBulkActionResponse,
        )
