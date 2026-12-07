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
        """Create a sync Trigger.dev client

        Args:
            api_key: API key for authentication. Falls back to the
                ``TRIGGERDEV_API_KEY`` environment variable.
            base_url: Override the default API base URL. Falls back to the
                ``TRIGGERDEV_API_URL`` environment variable.
            timeout: Request timeout in seconds, or an ``httpx2.Timeout``.
            max_retries: Maximum number of retries for failed requests.
            http_client: Pre-configured ``httpx2.Client`` instance.
            default_headers: Additional headers sent with every request.
        """
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            http_client=http_client,
            default_headers=default_headers,
        )

    @cached_property
    def batches(self) -> Batches:
        """Access the batches resource"""
        return Batches(self)

    @cached_property
    def bulk_actions(self) -> BulkActions:
        """Access the bulk actions resource"""
        return BulkActions(self)

    @cached_property
    def errors(self) -> Errors:
        """Access the errors resource"""
        return Errors(self)

    @cached_property
    def tasks(self) -> Tasks:
        """Access the tasks resource"""
        return Tasks(self)

    @cached_property
    def runs(self) -> Runs:
        """Access the runs resource"""
        return Runs(self)

    @cached_property
    def schedules(self) -> Schedules:
        """Access the schedules resource"""
        return Schedules(self)

    @cached_property
    def sessions(self) -> Sessions:
        """Access the sessions resource"""
        return Sessions(self)

    @cached_property
    def waitpoints(self) -> Waitpoints:
        """Access the waitpoints resource"""
        return Waitpoints(self)

    @cached_property
    def webhooks(self) -> Webhooks:
        """Access the webhooks resource"""
        return Webhooks(self)

    def __enter__(self) -> Client:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()
