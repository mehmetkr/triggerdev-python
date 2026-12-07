"""Tasks resource client."""

from __future__ import annotations

from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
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
    ) -> TriggerTaskResponse:
        """Trigger a single task run

        Args:
            task_id: The task identifier.
            payload: The task payload.
            context: Additional context for the run.
            options: Trigger options (queue, concurrency, delay, etc.).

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
            f"/api/v1/tasks/{task_id}/trigger",
            cast_to=TriggerTaskResponse,
            body=body,
        )

    def batch_trigger(
        self,
        task_id: str,
        *,
        items: list[dict[str, Any]],
    ) -> BatchTriggerTaskResponse:
        """Trigger multiple runs of the same task

        Args:
            task_id: The task identifier.
            items: List of trigger items, each with payload and options.

        Returns:
            The batch response with individual run handles.
        """
        return self._request(
            "POST",
            f"/api/v1/tasks/{task_id}/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
        )

    def batch_trigger_multi(
        self,
        *,
        items: list[dict[str, Any]],
    ) -> BatchTriggerTaskResponse:
        """Trigger runs across multiple different tasks

        Args:
            items: List of trigger items, each specifying a task ID, payload,
                and options.

        Returns:
            The batch response with individual run handles.
        """
        return self._request(
            "POST",
            "/api/v1/tasks/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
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
    ) -> TriggerTaskResponse:
        """Trigger a single task run

        Args:
            task_id: The task identifier.
            payload: The task payload.
            context: Additional context for the run.
            options: Trigger options (queue, concurrency, delay, etc.).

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
            f"/api/v1/tasks/{task_id}/trigger",
            cast_to=TriggerTaskResponse,
            body=body,
        )

    async def batch_trigger(
        self,
        task_id: str,
        *,
        items: list[dict[str, Any]],
    ) -> BatchTriggerTaskResponse:
        """Trigger multiple runs of the same task

        Args:
            task_id: The task identifier.
            items: List of trigger items, each with payload and options.

        Returns:
            The batch response with individual run handles.
        """
        return await self._request(
            "POST",
            f"/api/v1/tasks/{task_id}/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
        )

    async def batch_trigger_multi(
        self,
        *,
        items: list[dict[str, Any]],
    ) -> BatchTriggerTaskResponse:
        """Trigger runs across multiple different tasks

        Args:
            items: List of trigger items, each specifying a task ID, payload,
                and options.

        Returns:
            The batch response with individual run handles.
        """
        return await self._request(
            "POST",
            "/api/v1/tasks/batch",
            cast_to=BatchTriggerTaskResponse,
            body={"items": items},
        )
