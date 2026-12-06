"""Schedules resource client."""

from __future__ import annotations

from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncOffsetPage, SyncOffsetPage
from triggerdev.types.schedules import (
    GetTimezonesResult,
    ListSchedulesResult,
    ScheduleObject,
)


class Schedules(SyncAPIResource):
    """Methods for managing schedules."""

    def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
    ) -> SyncOffsetPage[ScheduleObject]:
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = self._request(
            "GET",
            "/api/v1/schedules",
            cast_to=ListSchedulesResult,
            params=params or None,
        )
        current_page = result.pagination.current_page if result.pagination else None
        total_pages = result.pagination.total_pages if result.pagination else None
        count = result.pagination.count if result.pagination else None
        next_page_num = (current_page + 1) if current_page is not None else None

        def fetch_next() -> SyncOffsetPage[ScheduleObject]:
            return self.list(
                page=next_page_num,
                per_page=per_page,
            )

        has_next = current_page is not None and total_pages is not None and current_page < total_pages
        return SyncOffsetPage(
            data=result.data,
            current_page=current_page,
            total_pages=total_pages,
            count=count,
            fetch_next=fetch_next if has_next else None,
        )

    def create(
        self,
        *,
        task: str,
        cron: str,
        deduplication_key: str,
        external_id: str | None = None,
        timezone: str | None = None,
    ) -> ScheduleObject:
        body: dict[str, Any] = {
            "task": task,
            "cron": cron,
            "deduplicationKey": deduplication_key,
        }
        if external_id is not None:
            body["externalId"] = external_id
        if timezone is not None:
            body["timezone"] = timezone
        return self._request(
            "POST",
            "/api/v1/schedules",
            cast_to=ScheduleObject,
            body=body,
        )

    def retrieve(self, schedule_id: str) -> ScheduleObject:
        return self._request(
            "GET",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=ScheduleObject,
        )

    def update(
        self,
        schedule_id: str,
        *,
        task: str,
        cron: str,
        external_id: str | None = None,
        timezone: str | None = None,
    ) -> ScheduleObject:
        body: dict[str, Any] = {
            "task": task,
            "cron": cron,
        }
        if external_id is not None:
            body["externalId"] = external_id
        if timezone is not None:
            body["timezone"] = timezone
        return self._request(
            "PUT",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=ScheduleObject,
            body=body,
        )

    def delete(self, schedule_id: str) -> None:
        self._request(
            "DELETE",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=None,
        )

    def activate(self, schedule_id: str) -> ScheduleObject:
        return self._request(
            "POST",
            f"/api/v1/schedules/{schedule_id}/activate",
            cast_to=ScheduleObject,
        )

    def deactivate(self, schedule_id: str) -> ScheduleObject:
        return self._request(
            "POST",
            f"/api/v1/schedules/{schedule_id}/deactivate",
            cast_to=ScheduleObject,
        )

    def timezones(
        self,
        *,
        exclude_utc: bool = False,
    ) -> GetTimezonesResult:
        params: dict[str, Any] = {}
        if exclude_utc:
            params["excludeUtc"] = "true"
        return self._request(
            "GET",
            "/api/v1/timezones",
            cast_to=GetTimezonesResult,
            params=params or None,
        )


class AsyncSchedules(AsyncAPIResource):
    """Async methods for managing schedules."""

    async def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
    ) -> AsyncOffsetPage[ScheduleObject]:
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = await self._request(
            "GET",
            "/api/v1/schedules",
            cast_to=ListSchedulesResult,
            params=params or None,
        )
        current_page = result.pagination.current_page if result.pagination else None
        total_pages = result.pagination.total_pages if result.pagination else None
        count = result.pagination.count if result.pagination else None
        next_page_num = (current_page + 1) if current_page is not None else None

        async def fetch_next() -> AsyncOffsetPage[ScheduleObject]:
            return await self.list(
                page=next_page_num,
                per_page=per_page,
            )

        has_next = current_page is not None and total_pages is not None and current_page < total_pages
        return AsyncOffsetPage(
            data=result.data,
            current_page=current_page,
            total_pages=total_pages,
            count=count,
            fetch_next=fetch_next if has_next else None,
        )

    async def create(
        self,
        *,
        task: str,
        cron: str,
        deduplication_key: str,
        external_id: str | None = None,
        timezone: str | None = None,
    ) -> ScheduleObject:
        body: dict[str, Any] = {
            "task": task,
            "cron": cron,
            "deduplicationKey": deduplication_key,
        }
        if external_id is not None:
            body["externalId"] = external_id
        if timezone is not None:
            body["timezone"] = timezone
        return await self._request(
            "POST",
            "/api/v1/schedules",
            cast_to=ScheduleObject,
            body=body,
        )

    async def retrieve(self, schedule_id: str) -> ScheduleObject:
        return await self._request(
            "GET",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=ScheduleObject,
        )

    async def update(
        self,
        schedule_id: str,
        *,
        task: str,
        cron: str,
        external_id: str | None = None,
        timezone: str | None = None,
    ) -> ScheduleObject:
        body: dict[str, Any] = {
            "task": task,
            "cron": cron,
        }
        if external_id is not None:
            body["externalId"] = external_id
        if timezone is not None:
            body["timezone"] = timezone
        return await self._request(
            "PUT",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=ScheduleObject,
            body=body,
        )

    async def delete(self, schedule_id: str) -> None:
        await self._request(
            "DELETE",
            f"/api/v1/schedules/{schedule_id}",
            cast_to=None,
        )

    async def activate(self, schedule_id: str) -> ScheduleObject:
        return await self._request(
            "POST",
            f"/api/v1/schedules/{schedule_id}/activate",
            cast_to=ScheduleObject,
        )

    async def deactivate(self, schedule_id: str) -> ScheduleObject:
        return await self._request(
            "POST",
            f"/api/v1/schedules/{schedule_id}/deactivate",
            cast_to=ScheduleObject,
        )

    async def timezones(
        self,
        *,
        exclude_utc: bool = False,
    ) -> GetTimezonesResult:
        params: dict[str, Any] = {}
        if exclude_utc:
            params["excludeUtc"] = "true"
        return await self._request(
            "GET",
            "/api/v1/timezones",
            cast_to=GetTimezonesResult,
            params=params or None,
        )
