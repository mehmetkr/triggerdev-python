"""Errors resource client."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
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
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[ErrorListItem]:
        """List error groups with optional filters.

        Args:
            task_identifier: Filter by task identifier.
            version: Filter by task version.
            status: Filter by error status.
            search: Search term for error messages.
            from_date: Filter by creation date lower bound.
            to_date: Filter by creation date upper bound.
            period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of error list items.
        """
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
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncCursorPage[ErrorListItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                task_identifier=task_identifier,
                version=version,
                status=status,
                search=search,
                from_date=from_date,
                to_date=to_date,
                period=period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def retrieve(
        self,
        error_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Retrieve an error group by ID.

        Args:
            error_id: The error group identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The error object.
        """
        return self._request(
            "GET",
            f"/api/v1/errors/{quote(error_id)}",
            cast_to=ErrorObject,
            timeout=timeout,
        )

    def resolve(
        self,
        error_id: str,
        *,
        body: ResolveErrorBody | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark an error group as resolved.

        Args:
            error_id: The error group identifier.
            body: Optional resolve request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/resolve",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
            timeout=timeout,
        )

    def ignore(
        self,
        error_id: str,
        *,
        body: IgnoreErrorBody | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark an error group as ignored.

        Args:
            error_id: The error group identifier.
            body: Optional ignore request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/ignore",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
            timeout=timeout,
        )

    def unresolve(
        self,
        error_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark a resolved error group as unresolved.

        Args:
            error_id: The error group identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/unresolve",
            cast_to=ErrorObject,
            timeout=timeout,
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
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[ErrorListItem]:
        """List error groups with optional filters.

        Args:
            task_identifier: Filter by task identifier.
            version: Filter by task version.
            status: Filter by error status.
            search: Search term for error messages.
            from_date: Filter by creation date lower bound.
            to_date: Filter by creation date upper bound.
            period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of error list items.
        """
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
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncCursorPage[ErrorListItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                task_identifier=task_identifier,
                version=version,
                status=status,
                search=search,
                from_date=from_date,
                to_date=to_date,
                period=period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def retrieve(
        self,
        error_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Retrieve an error group by ID.

        Args:
            error_id: The error group identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The error object.
        """
        return await self._request(
            "GET",
            f"/api/v1/errors/{quote(error_id)}",
            cast_to=ErrorObject,
            timeout=timeout,
        )

    async def resolve(
        self,
        error_id: str,
        *,
        body: ResolveErrorBody | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark an error group as resolved.

        Args:
            error_id: The error group identifier.
            body: Optional resolve request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return await self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/resolve",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
            timeout=timeout,
        )

    async def ignore(
        self,
        error_id: str,
        *,
        body: IgnoreErrorBody | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark an error group as ignored.

        Args:
            error_id: The error group identifier.
            body: Optional ignore request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return await self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/ignore",
            cast_to=ErrorObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else {},
            timeout=timeout,
        )

    async def unresolve(
        self,
        error_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ErrorObject:
        """Mark a resolved error group as unresolved.

        Args:
            error_id: The error group identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated error object.
        """
        return await self._request(
            "POST",
            f"/api/v1/errors/{quote(error_id)}/unresolve",
            cast_to=ErrorObject,
            timeout=timeout,
        )
