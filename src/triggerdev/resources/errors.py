"""Errors resource client."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev.types.errors import (
    ErrorListItem,
    ErrorObject,
    IgnoreErrorBody,
    ListErrorsResult,
    ResolveErrorBody,
)

_List = list


def _build_errors_filter_params(
    *,
    task_identifier: _List[str] | None = None,
    version: _List[str] | None = None,
    status: _List[str] | None = None,
    search: str | None = None,
    from_date: str | datetime | None = None,
    to_date: str | datetime | None = None,
    period: str | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if task_identifier is not None:
        params["filter[taskIdentifier]"] = ",".join(task_identifier)
    if version is not None:
        params["filter[version]"] = ",".join(version)
    if status is not None:
        params["filter[status]"] = ",".join(status)
    if search is not None:
        params["filter[search]"] = search
    if from_date is not None:
        val = from_date.isoformat() if isinstance(from_date, datetime) else from_date
        params["filter[from]"] = val
    if to_date is not None:
        val = to_date.isoformat() if isinstance(to_date, datetime) else to_date
        params["filter[to]"] = val
    if period is not None:
        params["filter[period]"] = period
    if page_size is not None:
        params["page[size]"] = page_size
    if cursor_after is not None:
        params["page[after]"] = cursor_after
    if cursor_before is not None:
        params["page[before]"] = cursor_before

    return params


class Errors(SyncAPIResource):
    """Methods for managing error groups."""

    def list(
        self,
        *,
        task_identifier: _List[str] | None = None,
        version: _List[str] | None = None,
        status: _List[str] | None = None,
        search: str | None = None,
        from_date: str | datetime | None = None,
        to_date: str | datetime | None = None,
        period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
    ) -> SyncCursorPage[ErrorListItem]:
        params = _build_errors_filter_params(
            task_identifier=task_identifier,
            version=version,
            status=status,
            search=search,
            from_date=from_date,
            to_date=to_date,
            period=period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/errors",
            cast_to=ListErrorsResult,
            params=params or None,
        )
        next_cursor = result.pagination.next if result.pagination else None
        prev_cursor = result.pagination.previous if result.pagination else None

        def fetch_next() -> SyncCursorPage[ErrorListItem]:
            return self.list(
                task_identifier=task_identifier,
                version=version,
                status=status,
                search=search,
                from_date=from_date,
                to_date=to_date,
                period=period,
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return SyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    def retrieve(self, error_id: str) -> ErrorObject:
        return self._request(
            "GET",
            f"/api/v1/errors/{error_id}",
            cast_to=ErrorObject,
        )

    def resolve(
        self,
        error_id: str,
        *,
        body: ResolveErrorBody | None = None,
    ) -> ErrorObject:
        return self._request(
            "POST",
            f"/api/v1/errors/{error_id}/resolve",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
        )

    def ignore(
        self,
        error_id: str,
        *,
        body: IgnoreErrorBody | None = None,
    ) -> ErrorObject:
        return self._request(
            "POST",
            f"/api/v1/errors/{error_id}/ignore",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
        )

    def unresolve(self, error_id: str) -> ErrorObject:
        return self._request(
            "POST",
            f"/api/v1/errors/{error_id}/unresolve",
            cast_to=ErrorObject,
        )


class AsyncErrors(AsyncAPIResource):
    """Async methods for managing error groups."""

    async def list(
        self,
        *,
        task_identifier: _List[str] | None = None,
        version: _List[str] | None = None,
        status: _List[str] | None = None,
        search: str | None = None,
        from_date: str | datetime | None = None,
        to_date: str | datetime | None = None,
        period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
    ) -> AsyncCursorPage[ErrorListItem]:
        params = _build_errors_filter_params(
            task_identifier=task_identifier,
            version=version,
            status=status,
            search=search,
            from_date=from_date,
            to_date=to_date,
            period=period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/errors",
            cast_to=ListErrorsResult,
            params=params or None,
        )
        next_cursor = result.pagination.next if result.pagination else None
        prev_cursor = result.pagination.previous if result.pagination else None

        async def fetch_next() -> AsyncCursorPage[ErrorListItem]:
            return await self.list(
                task_identifier=task_identifier,
                version=version,
                status=status,
                search=search,
                from_date=from_date,
                to_date=to_date,
                period=period,
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return AsyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    async def retrieve(self, error_id: str) -> ErrorObject:
        return await self._request(
            "GET",
            f"/api/v1/errors/{error_id}",
            cast_to=ErrorObject,
        )

    async def resolve(
        self,
        error_id: str,
        *,
        body: ResolveErrorBody | None = None,
    ) -> ErrorObject:
        return await self._request(
            "POST",
            f"/api/v1/errors/{error_id}/resolve",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
        )

    async def ignore(
        self,
        error_id: str,
        *,
        body: IgnoreErrorBody | None = None,
    ) -> ErrorObject:
        return await self._request(
            "POST",
            f"/api/v1/errors/{error_id}/ignore",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
        )

    async def unresolve(self, error_id: str) -> ErrorObject:
        return await self._request(
            "POST",
            f"/api/v1/errors/{error_id}/unresolve",
            cast_to=ErrorObject,
        )
