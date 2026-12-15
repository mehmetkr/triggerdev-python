"""Queues resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncOffsetPage, SyncOffsetPage
from triggerdev._url import quote
from triggerdev.types.queues import ListQueuesResult, QueueObject


class Queues(SyncAPIResource):
    """Methods for managing queues."""

    def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncOffsetPage[QueueObject]:
        """List all queues with optional pagination.

        Args:
            page: Page number (1-based).
            per_page: Number of queues per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of queue objects.
        """
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = self._request(
            "GET",
            "/api/v1/queues",
            cast_to=ListQueuesResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncOffsetPage[QueueObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    def retrieve(
        self,
        queue_param: str,
        *,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Retrieve a queue by ID, task name, or custom name.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The queue object.
        """
        params: dict[str, Any] = {}
        if queue_type is not None:
            params["type"] = queue_type
        return self._request(
            "GET",
            f"/api/v1/queues/{quote(queue_param)}",
            cast_to=QueueObject,
            params=params or None,
            timeout=timeout,
        )

    def pause(
        self,
        queue_param: str,
        *,
        action: Literal["pause", "resume"],
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Pause or resume a queue.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            action: Whether to pause or resume the queue.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {"action": action}
        if queue_type is not None:
            body["type"] = queue_type
        return self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/pause",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )

    def override_concurrency(
        self,
        queue_param: str,
        *,
        concurrency_limit: int,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Override the concurrency limit of a queue.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            concurrency_limit: The new concurrency limit (0-100000).
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {"concurrencyLimit": concurrency_limit}
        if queue_type is not None:
            body["type"] = queue_type
        return self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/concurrency/override",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )

    def reset_concurrency(
        self,
        queue_param: str,
        *,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Reset the concurrency limit of a queue to its base value.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {}
        if queue_type is not None:
            body["type"] = queue_type
        return self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/concurrency/reset",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )


class AsyncQueues(AsyncAPIResource):
    """Async methods for managing queues."""

    async def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncOffsetPage[QueueObject]:
        """List all queues with optional pagination.

        Args:
            page: Page number (1-based).
            per_page: Number of queues per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of queue objects.
        """
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = await self._request(
            "GET",
            "/api/v1/queues",
            cast_to=ListQueuesResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncOffsetPage[QueueObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    async def retrieve(
        self,
        queue_param: str,
        *,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Retrieve a queue by ID, task name, or custom name.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The queue object.
        """
        params: dict[str, Any] = {}
        if queue_type is not None:
            params["type"] = queue_type
        return await self._request(
            "GET",
            f"/api/v1/queues/{quote(queue_param)}",
            cast_to=QueueObject,
            params=params or None,
            timeout=timeout,
        )

    async def pause(
        self,
        queue_param: str,
        *,
        action: Literal["pause", "resume"],
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Pause or resume a queue.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            action: Whether to pause or resume the queue.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {"action": action}
        if queue_type is not None:
            body["type"] = queue_type
        return await self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/pause",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )

    async def override_concurrency(
        self,
        queue_param: str,
        *,
        concurrency_limit: int,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Override the concurrency limit of a queue.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            concurrency_limit: The new concurrency limit (0-100000).
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {"concurrencyLimit": concurrency_limit}
        if queue_type is not None:
            body["type"] = queue_type
        return await self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/concurrency/override",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )

    async def reset_concurrency(
        self,
        queue_param: str,
        *,
        queue_type: Literal["id", "task", "custom"] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QueueObject:
        """Reset the concurrency limit of a queue to its base value.

        Args:
            queue_param: The queue ID, task ID, or custom queue name.
            queue_type: How to interpret queue_param (id, task, or custom).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated queue object.
        """
        body: dict[str, Any] = {}
        if queue_type is not None:
            body["type"] = queue_type
        return await self._request(
            "POST",
            f"/api/v1/queues/{quote(queue_param)}/concurrency/reset",
            cast_to=QueueObject,
            body=body,
            timeout=timeout,
        )
