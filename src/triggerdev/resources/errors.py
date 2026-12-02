"""Errors resource client."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev.types.errors import (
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
    ) -> ListErrorsResult:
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
        return self._request(
            "GET",
            "/api/v1/errors",
            cast_to=ListErrorsResult,
            params=params or None,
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
    ) -> ListErrorsResult:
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
        return await self._request(
            "GET",
            "/api/v1/errors",
            cast_to=ListErrorsResult,
            params=params or None,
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
