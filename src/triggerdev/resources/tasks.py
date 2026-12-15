"""Tasks resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._url import quote
from triggerdev.types.tasks import (
    BatchTriggerTaskResponse,
    TriggerTaskResponse,
)


class Tasks(SyncAPIResource):
    """Methods for triggering and batch-triggering tasks."""

    def trigger(
        self,
        task_id: str,
        *,
        payload: object | None = None,
        context: object | None = None,
        options: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> TriggerTaskResponse:
        """Trigger a single task run.

        Args:
            task_id: The task identifier.
            payload: The task payload.
            context: Additional context for the run.
            options: Trigger options (queue, concurrency, delay, etc.).
            timeout: Override the client-level timeout for this request.

        Returns:
            The triggered run handle with its ID.
        """
        body: dict[str, Any] = {}
        if payload is not None:
            body["payload"] = payload
        if context is not None:
            body["context"] = context
        if options is not None:
            body["options"] = options
        return self._request(
            "POST",
            f"/api/v1/tasks/{quote(task_id)}/trigger",
            cast_to=TriggerTaskResponse,
            body=body,
            timeout=timeout,
        )

    def batch_trigger(
        self,
        task_id: str,
        *,
        items: list[dict[str, Any]],
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchTriggerTaskResponse:
        """Trigger multiple runs of a single task.

        Args:
            task_id: The task identifier.
            items: List of trigger payloads for each run.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch trigger response with run handles.
        """
        return self._request(
            "POST",
            f"/api/v1/tasks/{quote(task_id)}/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
            timeout=timeout,
        )

    def batch_trigger_multi(
        self,
        *,
        items: list[dict[str, Any]],
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchTriggerTaskResponse:
        """Trigger runs across multiple different tasks.

        Args:
            items: List of trigger payloads, each specifying a task ID.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch trigger response with run handles.
        """
        return self._request(
            "POST",
            "/api/v1/tasks/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
            timeout=timeout,
        )


class AsyncTasks(AsyncAPIResource):
    """Async methods for triggering and batch-triggering tasks."""

    async def trigger(
        self,
        task_id: str,
        *,
        payload: object | None = None,
        context: object | None = None,
        options: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> TriggerTaskResponse:
        """Trigger a single task run.

        Args:
            task_id: The task identifier.
            payload: The task payload.
            context: Additional context for the run.
            options: Trigger options (queue, concurrency, delay, etc.).
            timeout: Override the client-level timeout for this request.

        Returns:
            The triggered run handle with its ID.
        """
        body: dict[str, Any] = {}
        if payload is not None:
            body["payload"] = payload
        if context is not None:
            body["context"] = context
        if options is not None:
            body["options"] = options
        return await self._request(
            "POST",
            f"/api/v1/tasks/{quote(task_id)}/trigger",
            cast_to=TriggerTaskResponse,
            body=body,
            timeout=timeout,
        )

    async def batch_trigger(
        self,
        task_id: str,
        *,
        items: list[dict[str, Any]],
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchTriggerTaskResponse:
        """Trigger multiple runs of a single task.

        Args:
            task_id: The task identifier.
            items: List of trigger payloads for each run.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch trigger response with run handles.
        """
        return await self._request(
            "POST",
            f"/api/v1/tasks/{quote(task_id)}/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
            timeout=timeout,
        )

    async def batch_trigger_multi(
        self,
        *,
        items: list[dict[str, Any]],
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchTriggerTaskResponse:
        """Trigger runs across multiple different tasks.

        Args:
            items: List of trigger payloads, each specifying a task ID.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch trigger response with run handles.
        """
        return await self._request(
            "POST",
            "/api/v1/tasks/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
            timeout=timeout,
        )
