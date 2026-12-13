"""Queue resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field

from triggerdev._models import _ApiModel
from triggerdev.types.shared import QueueType

QueueVersion = Literal["V1", "V2"]


class QueueConcurrency(_ApiModel):
    """Detailed concurrency information for V1 queues."""

    current: int | None = None
    base: int | None = None
    override: int | None = None
    overridden_at: AwareDatetime | None = Field(
        default=None,
        alias="overriddenAt",
    )
    overridden_by: str | None = Field(
        default=None,
        alias="overriddenBy",
    )


class QueueObject(_ApiModel):
    """A queue row."""

    id: str
    name: str
    type: QueueType
    version: QueueVersion
    running: int
    queued: int
    paused: bool
    concurrency_limit: int | None = Field(
        default=None,
        alias="concurrencyLimit",
    )
    concurrency: QueueConcurrency | None = None


class PauseQueueRequestBody(_ApiModel):
    """Body for POST /api/v1/queues/{queueParam}/pause."""

    type: Literal["id", "task", "custom"] | None = None
    action: Literal["pause", "resume"]


class OverrideQueueConcurrencyRequestBody(_ApiModel):
    """Body for POST /api/v1/queues/{queueParam}/concurrency/override."""

    type: Literal["id", "task", "custom"] | None = None
    concurrency_limit: int = Field(
        ...,
        alias="concurrencyLimit",
        ge=0,
        le=100000,
    )


class ResetQueueConcurrencyRequestBody(_ApiModel):
    """Body for POST /api/v1/queues/{queueParam}/concurrency/reset."""

    type: Literal["id", "task", "custom"] | None = None


class QueuesPagination(_ApiModel):
    """Offset-based pagination for queue listings."""

    current_page: int | None = Field(
        default=None,
        alias="currentPage",
    )
    total_pages: int | None = Field(
        default=None,
        alias="totalPages",
    )
    count: int | None = None


class ListQueuesResult(_ApiModel):
    """A page of queues."""

    data: list[QueueObject]
    pagination: QueuesPagination


__all__ = [
    "ListQueuesResult",
    "OverrideQueueConcurrencyRequestBody",
    "PauseQueueRequestBody",
    "QueueConcurrency",
    "QueueObject",
    "QueueVersion",
    "QueuesPagination",
    "ResetQueueConcurrencyRequestBody",
]
