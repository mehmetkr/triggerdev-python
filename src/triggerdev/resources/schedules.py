"""Schedules resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncOffsetPage, SyncOffsetPage
from triggerdev._url import quote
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
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncOffsetPage[ScheduleObject]:
        """List schedules with optional pagination.

        Args:
            page: Page number to retrieve.
            per_page: Number of items per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of schedule objects.
        """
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
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncOffsetPage[ScheduleObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    def create(
        self,
        *,
        task: str,
        cron: str,
        deduplication_key: str,
        external_id: str | None = None,
        timezone: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Create a new schedule.

        Args:
            task: The task identifier to schedule.
            cron: Cron expression for the schedule.
            deduplication_key: Key to prevent duplicate schedules.
            external_id: Optional external identifier.
            timezone: IANA timezone for the cron expression.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created schedule object.
        """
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
            timeout=timeout,
        )

    def retrieve(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Retrieve a schedule by ID.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The schedule object.
        """
        return self._request(
            "GET",
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    def update(
        self,
        schedule_id: str,
        *,
        task: str,
        cron: str,
        external_id: str | None = None,
        timezone: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Update an existing schedule.

        Args:
            schedule_id: The schedule identifier.
            task: The task identifier to schedule.
            cron: Cron expression for the schedule.
            external_id: Optional external identifier.
            timezone: IANA timezone for the cron expression.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated schedule object.
        """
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
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=ScheduleObject,
            body=body,
            timeout=timeout,
        )

    def delete(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> None:
        """Delete a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.
        """
        self._request(
            "DELETE",
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=None,
            timeout=timeout,
        )

    def activate(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Activate a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The activated schedule object.
        """
        return self._request(
            "POST",
            f"/api/v1/schedules/{quote(schedule_id)}/activate",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    def deactivate(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Deactivate a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The deactivated schedule object.
        """
        return self._request(
            "POST",
            f"/api/v1/schedules/{quote(schedule_id)}/deactivate",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    def timezones(
        self,
        *,
        exclude_utc: bool = False,
        timeout: float | httpx2.Timeout | None = None,
    ) -> GetTimezonesResult:
        """List supported timezones.

        Args:
            exclude_utc: Exclude UTC from the list.
            timeout: Override the client-level timeout for this request.

        Returns:
            The available timezones.
        """
        params: dict[str, Any] = {}
        if exclude_utc:
            params["excludeUtc"] = "true"
        return self._request(
            "GET",
            "/api/v1/timezones",
            cast_to=GetTimezonesResult,
            params=params or None,
            timeout=timeout,
        )


class AsyncSchedules(AsyncAPIResource):
    """Async methods for managing schedules."""

    async def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncOffsetPage[ScheduleObject]:
        """List schedules with optional pagination.

        Args:
            page: Page number to retrieve.
            per_page: Number of items per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of schedule objects.
        """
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
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncOffsetPage[ScheduleObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    async def create(
        self,
        *,
        task: str,
        cron: str,
        deduplication_key: str,
        external_id: str | None = None,
        timezone: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Create a new schedule.

        Args:
            task: The task identifier to schedule.
            cron: Cron expression for the schedule.
            deduplication_key: Key to prevent duplicate schedules.
            external_id: Optional external identifier.
            timezone: IANA timezone for the cron expression.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created schedule object.
        """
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
            timeout=timeout,
        )

    async def retrieve(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Retrieve a schedule by ID.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The schedule object.
        """
        return await self._request(
            "GET",
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    async def update(
        self,
        schedule_id: str,
        *,
        task: str,
        cron: str,
        external_id: str | None = None,
        timezone: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Update an existing schedule.

        Args:
            schedule_id: The schedule identifier.
            task: The task identifier to schedule.
            cron: Cron expression for the schedule.
            external_id: Optional external identifier.
            timezone: IANA timezone for the cron expression.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated schedule object.
        """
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
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=ScheduleObject,
            body=body,
            timeout=timeout,
        )

    async def delete(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> None:
        """Delete a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.
        """
        await self._request(
            "DELETE",
            f"/api/v1/schedules/{quote(schedule_id)}",
            cast_to=None,
            timeout=timeout,
        )

    async def activate(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Activate a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The activated schedule object.
        """
        return await self._request(
            "POST",
            f"/api/v1/schedules/{quote(schedule_id)}/activate",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    async def deactivate(
        self,
        schedule_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ScheduleObject:
        """Deactivate a schedule.

        Args:
            schedule_id: The schedule identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The deactivated schedule object.
        """
        return await self._request(
            "POST",
            f"/api/v1/schedules/{quote(schedule_id)}/deactivate",
            cast_to=ScheduleObject,
            timeout=timeout,
        )

    async def timezones(
        self,
        *,
        exclude_utc: bool = False,
        timeout: float | httpx2.Timeout | None = None,
    ) -> GetTimezonesResult:
        """List supported timezones.

        Args:
            exclude_utc: Exclude UTC from the list.
            timeout: Override the client-level timeout for this request.

        Returns:
            The available timezones.
        """
        params: dict[str, Any] = {}
        if exclude_utc:
            params["excludeUtc"] = "true"
        return await self._request(
            "GET",
            "/api/v1/timezones",
            cast_to=GetTimezonesResult,
            params=params or None,
            timeout=timeout,
        )
