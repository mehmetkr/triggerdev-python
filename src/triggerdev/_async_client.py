"""Trigger.dev async client."""

from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

from triggerdev._base_client import AsyncBaseClient
from triggerdev.resources.batches import AsyncBatches
from triggerdev.resources.bulk_actions import AsyncBulkActions
from triggerdev.resources.errors import AsyncErrors
from triggerdev.resources.runs import AsyncRuns
from triggerdev.resources.schedules import AsyncSchedules
from triggerdev.resources.sessions import AsyncSessions
from triggerdev.resources.tasks import AsyncTasks
from triggerdev.resources.waitpoints import AsyncWaitpoints
from triggerdev.resources.webhooks import AsyncWebhooks

if TYPE_CHECKING:
    import httpx2


class AsyncClient(AsyncBaseClient):
    """Async client for the Trigger.dev management API."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
        max_retries: int | None = None,
        http_client: httpx2.AsyncClient | None = None,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            http_client=http_client,
            default_headers=default_headers,
        )

    @cached_property
    def batches(self) -> AsyncBatches:
        return AsyncBatches(self)

    @cached_property
    def bulk_actions(self) -> AsyncBulkActions:
        return AsyncBulkActions(self)

    @cached_property
    def errors(self) -> AsyncErrors:
        return AsyncErrors(self)

    @cached_property
    def tasks(self) -> AsyncTasks:
        return AsyncTasks(self)

    @cached_property
    def runs(self) -> AsyncRuns:
        return AsyncRuns(self)

    @cached_property
    def schedules(self) -> AsyncSchedules:
        return AsyncSchedules(self)

    @cached_property
    def sessions(self) -> AsyncSessions:
        return AsyncSessions(self)

    @cached_property
    def waitpoints(self) -> AsyncWaitpoints:
        return AsyncWaitpoints(self)

    @cached_property
    def webhooks(self) -> AsyncWebhooks:
        return AsyncWebhooks(self)

    async def __aenter__(self) -> AsyncClient:
        return self

    async def __aexit__(self, *_args: object) -> None:
        await self.aclose()
