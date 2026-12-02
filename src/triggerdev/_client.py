"""Trigger.dev sync client."""

from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

from triggerdev._base_client import BaseClient
from triggerdev.resources.batches import Batches
from triggerdev.resources.bulk_actions import BulkActions
from triggerdev.resources.errors import Errors
from triggerdev.resources.runs import Runs
from triggerdev.resources.schedules import Schedules
from triggerdev.resources.sessions import Sessions
from triggerdev.resources.tasks import Tasks
from triggerdev.resources.waitpoints import Waitpoints
from triggerdev.resources.webhooks import Webhooks

if TYPE_CHECKING:
    import httpx2


class Client(BaseClient):
    """Sync client for the Trigger.dev management API."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
        max_retries: int | None = None,
        http_client: httpx2.Client | None = None,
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
    def tasks(self) -> Tasks:
        return Tasks(self)

    @cached_property
    def runs(self) -> Runs:
        return Runs(self)

    @cached_property
    def schedules(self) -> Schedules:
        return Schedules(self)

    @cached_property
    def sessions(self) -> Sessions:
        return Sessions(self)

    @cached_property
    def batches(self) -> Batches:
        return Batches(self)

    @cached_property
    def waitpoints(self) -> Waitpoints:
        return Waitpoints(self)

    @cached_property
    def webhooks(self) -> Webhooks:
        return Webhooks(self)

    @cached_property
    def bulk_actions(self) -> BulkActions:
        return BulkActions(self)

    @cached_property
    def errors(self) -> Errors:
        return Errors(self)

    def __enter__(self) -> Client:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()
