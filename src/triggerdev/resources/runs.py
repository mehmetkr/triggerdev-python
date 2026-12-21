"""Runs resource client."""

from __future__ import annotations

import asyncio
import time
from datetime import datetime
from typing import TYPE_CHECKING, Any

from triggerdev._base_client import RAW, AsyncAPIResource, SyncAPIResource
from triggerdev._exceptions import PollingTimeoutError
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.runs import (
    AddTagsResponse,
    CancelRunResponse,
    ListRunItem,
    ListRunsResult,
    ListRunStatus,
    ReplayRunResponse,
    RetrieveRunResponse,
    RunResultResponse,
    UpdateMetadataResponse,
)

if TYPE_CHECKING:
    import httpx2

    from triggerdev.types.shared import TTL, Machine, RunTags

TERMINAL_STATUSES: frozenset[str] = frozenset(
    {
        "COMPLETED",
        "CANCELED",
        "FAILED",
        "CRASHED",
        "INTERRUPTED",
        "SYSTEM_FAILURE",
        "EXPIRED",
    }
)


def _build_runs_filter_params(
    *,
    status: list[ListRunStatus] | None = None,
    task_identifier: list[str] | None = None,
    version: list[str] | None = None,
    bulk_action: str | None = None,
    schedule: str | None = None,
    is_test: bool | None = None,
    tag: list[str] | None = None,
    error: str | None = None,
    created_at_from: str | datetime | None = None,
    created_at_to: str | datetime | None = None,
    created_at_period: str | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if status is not None:
        params["filter[status]"] = ",".join(status)
    if task_identifier is not None:
        params["filter[taskIdentifier]"] = ",".join(task_identifier)
    if version is not None:
        params["filter[version]"] = ",".join(version)
    if bulk_action is not None:
        params["filter[bulkAction]"] = bulk_action
    if schedule is not None:
        params["filter[schedule]"] = schedule
    if is_test is not None:
        params["filter[isTest]"] = str(is_test).lower()
    if tag is not None:
        params["filter[tag]"] = ",".join(tag)
    if error is not None:
        params["filter[error]"] = error
    if created_at_from is not None:
        val = created_at_from.isoformat() if isinstance(created_at_from, datetime) else created_at_from
        params["filter[createdAt][from]"] = val
    if created_at_to is not None:
        val = created_at_to.isoformat() if isinstance(created_at_to, datetime) else created_at_to
        params["filter[createdAt][to]"] = val
    if created_at_period is not None:
        params["filter[createdAt][period]"] = created_at_period
    if page_size is not None:
        params["page[size]"] = page_size
    if cursor_after is not None:
        params["page[after]"] = cursor_after
    if cursor_before is not None:
        params["page[before]"] = cursor_before

    return params


_List = list


class Runs(SyncAPIResource):
    """Methods for managing runs."""

    def list(
        self,
        *,
        status: _List[ListRunStatus] | None = None,
        task_identifier: _List[str] | None = None,
        version: _List[str] | None = None,
        bulk_action: str | None = None,
        schedule: str | None = None,
        is_test: bool | None = None,
        tag: _List[str] | None = None,
        error: str | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[ListRunItem]:
        """List runs with optional filters.

        Args:
            status: Filter by run status.
            task_identifier: Filter by task identifier.
            version: Filter by task version.
            bulk_action: Filter by bulk action ID.
            schedule: Filter by schedule ID.
            is_test: Filter by test mode.
            tag: Filter by tags.
            error: Filter by error message.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of run list items.
        """
        params = _build_runs_filter_params(
            status=status,
            task_identifier=task_identifier,
            version=version,
            bulk_action=bulk_action,
            schedule=schedule,
            is_test=is_test,
            tag=tag,
            error=error,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/runs",
            cast_to=ListRunsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncCursorPage[ListRunItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                status=status,
                task_identifier=task_identifier,
                version=version,
                bulk_action=bulk_action,
                schedule=schedule,
                is_test=is_test,
                tag=tag,
                error=error,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def retrieve(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RetrieveRunResponse:
        """Retrieve a run by ID.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The run details.
        """
        return self._request(
            "GET",
            f"/api/v3/runs/{quote(run_id)}",
            cast_to=RetrieveRunResponse,
            timeout=timeout,
        )

    def result(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RunResultResponse:
        """Retrieve the output of a completed run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The run result.
        """
        return self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/result",
            cast_to=RunResultResponse,
            timeout=timeout,
        )

    def events(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve events for a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw event data.
        """
        return self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/events",
            cast_to=RAW,
            timeout=timeout,
        )

    def trace(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve the full trace for a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw trace data.
        """
        return self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/trace",
            cast_to=RAW,
            timeout=timeout,
        )

    def trace_paged(
        self,
        run_id: str,
        *,
        page_size: int | None = None,
        page_after: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated trace for a run.

        Args:
            run_id: The run identifier.
            page_size: Number of trace events per page.
            page_after: Cursor for the next page of trace events.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw paginated trace data.
        """
        params: dict[str, Any] = {}
        if page_size is not None:
            params["page[size]"] = page_size
        if page_after is not None:
            params["page[after]"] = page_after
        return self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/trace",
            cast_to=RAW,
            params=params or None,
            timeout=timeout,
        )

    def replay(
        self,
        run_id: str,
        *,
        payload: object | None = None,
        payload_type: str | None = None,
        metadata: dict[str, object] | None = None,
        tags: RunTags | None = None,
        queue: str | None = None,
        concurrency_key: str | None = None,
        machine: Machine | None = None,
        version: str | None = None,
        region: str | None = None,
        delay: str | None = None,
        ttl: TTL | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        max_attempts: int | None = None,
        max_duration: float | None = None,
        priority: float | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ReplayRunResponse:
        """Replay a run with optional overrides.

        Args:
            run_id: The run identifier.
            payload: Override the original payload.
            payload_type: Override the payload content type.
            metadata: Override run metadata.
            tags: Override run tags.
            queue: Override the queue name.
            concurrency_key: Override the concurrency key.
            machine: Override the machine preset.
            version: Override the task version.
            region: Override the execution region.
            delay: Delay before the replayed run starts.
            ttl: Time-to-live for the replayed run.
            idempotency_key: Idempotency key for the replay.
            idempotency_key_ttl: TTL for the idempotency key.
            max_attempts: Maximum retry attempts.
            max_duration: Maximum run duration in seconds.
            priority: Run priority.
            timeout: Override the client-level timeout for this request.

        Returns:
            The replayed run.
        """
        body: dict[str, Any] = {}
        if payload is not None:
            body["payload"] = payload
        if payload_type is not None:
            body["payloadType"] = payload_type
        if metadata is not None:
            body["metadata"] = metadata
        if tags is not None:
            body["tags"] = tags
        if queue is not None:
            body["queue"] = queue
        if concurrency_key is not None:
            body["concurrencyKey"] = concurrency_key
        if machine is not None:
            body["machine"] = machine
        if version is not None:
            body["version"] = version
        if region is not None:
            body["region"] = region
        if delay is not None:
            body["delay"] = delay
        if ttl is not None:
            body["ttl"] = ttl
        if idempotency_key is not None:
            body["idempotencyKey"] = idempotency_key
        if idempotency_key_ttl is not None:
            body["idempotencyKeyTTL"] = idempotency_key_ttl
        if max_attempts is not None:
            body["maxAttempts"] = max_attempts
        if max_duration is not None:
            body["maxDuration"] = max_duration
        if priority is not None:
            body["priority"] = priority
        return self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/replay",
            cast_to=ReplayRunResponse,
            body=body or None,
            timeout=timeout,
        )

    def cancel(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CancelRunResponse:
        """Cancel a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The cancellation response.
        """
        return self._request(
            "POST",
            f"/api/v2/runs/{quote(run_id)}/cancel",
            cast_to=CancelRunResponse,
            timeout=timeout,
        )

    def reschedule(
        self,
        run_id: str,
        *,
        delay: str | datetime,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RetrieveRunResponse:
        """Reschedule a delayed run.

        Args:
            run_id: The run identifier.
            delay: New delay as an ISO 8601 duration or datetime.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated run details.
        """
        delay_val: str = delay.isoformat() if isinstance(delay, datetime) else delay
        return self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/reschedule",
            cast_to=RetrieveRunResponse,
            body={"delay": delay_val},
            timeout=timeout,
        )

    def update_metadata(
        self,
        run_id: str,
        *,
        metadata: dict[str, Any],
        timeout: float | httpx2.Timeout | None = None,
    ) -> UpdateMetadataResponse:
        """Update metadata on a run.

        Args:
            run_id: The run identifier.
            metadata: Key-value pairs to set as the run metadata.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated metadata response.
        """
        return self._request(
            "PUT",
            f"/api/v1/runs/{quote(run_id)}/metadata",
            cast_to=UpdateMetadataResponse,
            body={"metadata": metadata},
            timeout=timeout,
        )

    def add_tags(
        self,
        run_id: str,
        *,
        tags: _List[str] | str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AddTagsResponse:
        """Add tags to a run.

        Args:
            run_id: The run identifier.
            tags: One or more tags to add.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated tags response.
        """
        tag_list = [tags] if isinstance(tags, str) else tags
        return self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/tags",
            cast_to=AddTagsResponse,
            body={"tags": tag_list},
            timeout=timeout,
        )

    def poll(
        self,
        run_id: str,
        *,
        interval: float = 1.0,
        poll_timeout: float = 300.0,
    ) -> RetrieveRunResponse:
        """Poll a run until it reaches a terminal status.

        Args:
            run_id: The run identifier.
            interval: Seconds between polls.
            poll_timeout: Maximum seconds to poll before raising.

        Returns:
            The run in a terminal state.

        Raises:
            PollingTimeoutError: If poll_timeout is exceeded.
        """
        start = time.monotonic()
        while True:
            response = self.retrieve(run_id)
            if response.status in TERMINAL_STATUSES:
                return response
            elapsed = time.monotonic() - start
            if elapsed + interval > poll_timeout:
                raise PollingTimeoutError(
                    run_id=run_id,
                    status=response.status,
                    elapsed=elapsed,
                )
            time.sleep(interval)


class AsyncRuns(AsyncAPIResource):
    """Async methods for managing runs."""

    async def list(
        self,
        *,
        status: _List[ListRunStatus] | None = None,
        task_identifier: _List[str] | None = None,
        version: _List[str] | None = None,
        bulk_action: str | None = None,
        schedule: str | None = None,
        is_test: bool | None = None,
        tag: _List[str] | None = None,
        error: str | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[ListRunItem]:
        """List runs with optional filters.

        Args:
            status: Filter by run status.
            task_identifier: Filter by task identifier.
            version: Filter by task version.
            bulk_action: Filter by bulk action ID.
            schedule: Filter by schedule ID.
            is_test: Filter by test mode.
            tag: Filter by tags.
            error: Filter by error message.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of run list items.
        """
        params = _build_runs_filter_params(
            status=status,
            task_identifier=task_identifier,
            version=version,
            bulk_action=bulk_action,
            schedule=schedule,
            is_test=is_test,
            tag=tag,
            error=error,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/runs",
            cast_to=ListRunsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncCursorPage[ListRunItem].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                status=status,
                task_identifier=task_identifier,
                version=version,
                bulk_action=bulk_action,
                schedule=schedule,
                is_test=is_test,
                tag=tag,
                error=error,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def retrieve(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RetrieveRunResponse:
        """Retrieve a run by ID.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The run details.
        """
        return await self._request(
            "GET",
            f"/api/v3/runs/{quote(run_id)}",
            cast_to=RetrieveRunResponse,
            timeout=timeout,
        )

    async def result(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RunResultResponse:
        """Retrieve the output of a completed run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The run result.
        """
        return await self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/result",
            cast_to=RunResultResponse,
            timeout=timeout,
        )

    async def events(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve events for a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw event data.
        """
        return await self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/events",
            cast_to=RAW,
            timeout=timeout,
        )

    async def trace(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve the full trace for a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw trace data.
        """
        return await self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/trace",
            cast_to=RAW,
            timeout=timeout,
        )

    async def trace_paged(
        self,
        run_id: str,
        *,
        page_size: int | None = None,
        page_after: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated trace for a run.

        Args:
            run_id: The run identifier.
            page_size: Number of trace events per page.
            page_after: Cursor for the next page of trace events.
            timeout: Override the client-level timeout for this request.

        Returns:
            The raw paginated trace data.
        """
        params: dict[str, Any] = {}
        if page_size is not None:
            params["page[size]"] = page_size
        if page_after is not None:
            params["page[after]"] = page_after
        return await self._request(
            "GET",
            f"/api/v1/runs/{quote(run_id)}/trace",
            cast_to=RAW,
            params=params or None,
            timeout=timeout,
        )

    async def replay(
        self,
        run_id: str,
        *,
        payload: object | None = None,
        payload_type: str | None = None,
        metadata: dict[str, object] | None = None,
        tags: RunTags | None = None,
        queue: str | None = None,
        concurrency_key: str | None = None,
        machine: Machine | None = None,
        version: str | None = None,
        region: str | None = None,
        delay: str | None = None,
        ttl: TTL | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        max_attempts: int | None = None,
        max_duration: float | None = None,
        priority: float | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ReplayRunResponse:
        """Replay a run with optional overrides.

        Args:
            run_id: The run identifier.
            payload: Override the original payload.
            payload_type: Override the payload content type.
            metadata: Override run metadata.
            tags: Override run tags.
            queue: Override the queue name.
            concurrency_key: Override the concurrency key.
            machine: Override the machine preset.
            version: Override the task version.
            region: Override the execution region.
            delay: Delay before the replayed run starts.
            ttl: Time-to-live for the replayed run.
            idempotency_key: Idempotency key for the replay.
            idempotency_key_ttl: TTL for the idempotency key.
            max_attempts: Maximum retry attempts.
            max_duration: Maximum run duration in seconds.
            priority: Run priority.
            timeout: Override the client-level timeout for this request.

        Returns:
            The replayed run.
        """
        body: dict[str, Any] = {}
        if payload is not None:
            body["payload"] = payload
        if payload_type is not None:
            body["payloadType"] = payload_type
        if metadata is not None:
            body["metadata"] = metadata
        if tags is not None:
            body["tags"] = tags
        if queue is not None:
            body["queue"] = queue
        if concurrency_key is not None:
            body["concurrencyKey"] = concurrency_key
        if machine is not None:
            body["machine"] = machine
        if version is not None:
            body["version"] = version
        if region is not None:
            body["region"] = region
        if delay is not None:
            body["delay"] = delay
        if ttl is not None:
            body["ttl"] = ttl
        if idempotency_key is not None:
            body["idempotencyKey"] = idempotency_key
        if idempotency_key_ttl is not None:
            body["idempotencyKeyTTL"] = idempotency_key_ttl
        if max_attempts is not None:
            body["maxAttempts"] = max_attempts
        if max_duration is not None:
            body["maxDuration"] = max_duration
        if priority is not None:
            body["priority"] = priority
        return await self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/replay",
            cast_to=ReplayRunResponse,
            body=body or None,
            timeout=timeout,
        )

    async def cancel(
        self,
        run_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CancelRunResponse:
        """Cancel a run.

        Args:
            run_id: The run identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The cancellation response.
        """
        return await self._request(
            "POST",
            f"/api/v2/runs/{quote(run_id)}/cancel",
            cast_to=CancelRunResponse,
            timeout=timeout,
        )

    async def reschedule(
        self,
        run_id: str,
        *,
        delay: str | datetime,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RetrieveRunResponse:
        """Reschedule a delayed run.

        Args:
            run_id: The run identifier.
            delay: New delay as an ISO 8601 duration or datetime.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated run details.
        """
        delay_val: str = delay.isoformat() if isinstance(delay, datetime) else delay
        return await self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/reschedule",
            cast_to=RetrieveRunResponse,
            body={"delay": delay_val},
            timeout=timeout,
        )

    async def update_metadata(
        self,
        run_id: str,
        *,
        metadata: dict[str, Any],
        timeout: float | httpx2.Timeout | None = None,
    ) -> UpdateMetadataResponse:
        """Update metadata on a run.

        Args:
            run_id: The run identifier.
            metadata: Key-value pairs to set as the run metadata.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated metadata response.
        """
        return await self._request(
            "PUT",
            f"/api/v1/runs/{quote(run_id)}/metadata",
            cast_to=UpdateMetadataResponse,
            body={"metadata": metadata},
            timeout=timeout,
        )

    async def add_tags(
        self,
        run_id: str,
        *,
        tags: _List[str] | str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AddTagsResponse:
        """Add tags to a run.

        Args:
            run_id: The run identifier.
            tags: One or more tags to add.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated tags response.
        """
        tag_list = [tags] if isinstance(tags, str) else tags
        return await self._request(
            "POST",
            f"/api/v1/runs/{quote(run_id)}/tags",
            cast_to=AddTagsResponse,
            body={"tags": tag_list},
            timeout=timeout,
        )

    async def poll(
        self,
        run_id: str,
        *,
        interval: float = 1.0,
        poll_timeout: float = 300.0,
    ) -> RetrieveRunResponse:
        """Poll a run until it reaches a terminal status.

        Args:
            run_id: The run identifier.
            interval: Seconds between polls.
            poll_timeout: Maximum seconds to poll before raising.

        Returns:
            The run in a terminal state.

        Raises:
            PollingTimeoutError: If poll_timeout is exceeded.
        """
        start = time.monotonic()
        while True:
            response = await self.retrieve(run_id)
            if response.status in TERMINAL_STATUSES:
                return response
            elapsed = time.monotonic() - start
            if elapsed + interval > poll_timeout:
                raise PollingTimeoutError(
                    run_id=run_id,
                    status=response.status,
                    elapsed=elapsed,
                )
            await asyncio.sleep(interval)
