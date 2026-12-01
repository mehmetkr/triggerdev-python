"""Bulk action resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field, TypeAdapter

from triggerdev._models import _ApiModel
from triggerdev.types.shared import QueueTypeName

BulkActionType = Literal["CANCEL", "REPLAY"]
"""Bulk action type."""

BulkActionStatus = Literal["PENDING", "COMPLETED", "ABORTED"]
"""Bulk action lifecycle status."""

BulkActionRunStatus = Literal[
    "PENDING_VERSION",
    "QUEUED",
    "EXECUTING",
    "REATTEMPTING",
    "FROZEN",
    "COMPLETED",
    "CANCELED",
    "FAILED",
    "CRASHED",
    "INTERRUPTED",
    "SYSTEM_FAILURE",
]
"""Run status values accepted in bulk action filters."""


class BulkActionCounts(_ApiModel):
    """Counts for a bulk action."""

    total: int
    success: int
    failure: int


class BulkActionObject(_ApiModel):
    """A bulk action."""

    id: str = Field(
        ...,
        examples=["bulk_1234"],
    )
    name: str | None = None
    type: BulkActionType
    status: BulkActionStatus
    counts: BulkActionCounts
    created_at: AwareDatetime = Field(
        ...,
        alias="createdAt",
    )
    completed_at: AwareDatetime | None = Field(
        default=None,
        alias="completedAt",
    )


class BulkActionFilter(_ApiModel):
    """Selects runs for a bulk action."""

    status: BulkActionRunStatus | list[BulkActionRunStatus] | None = None
    task_identifier: str | list[str] | None = Field(
        default=None,
        alias="taskIdentifier",
    )
    version: str | list[str] | None = None
    from_: str | int | float | None = Field(
        default=None,
        alias="from",
    )
    to: str | int | float | None = None
    period: str | None = None
    bulk_action: str | None = Field(
        default=None,
        alias="bulkAction",
    )
    tag: str | list[str] | None = None
    schedule: str | None = None
    is_test: bool | None = Field(
        default=None,
        alias="isTest",
    )
    batch: str | None = None
    queue: QueueTypeName | list[QueueTypeName] | None = None
    machine: str | list[str] | None = None
    region: str | list[str] | None = None


class CancelByFilterBody(_ApiModel):
    """Cancel runs selected by filter."""

    action: Literal["cancel"]
    filter: BulkActionFilter
    name: str | None = Field(
        default=None,
        max_length=255,
    )


class CancelByRunIdsBody(_ApiModel):
    """Cancel runs by explicit IDs."""

    action: Literal["cancel"]
    run_ids: list[str] = Field(
        ...,
        min_length=1,
        max_length=500,
        alias="runIds",
    )
    name: str | None = Field(
        default=None,
        max_length=255,
    )


class ReplayByFilterBody(_ApiModel):
    """Replay runs selected by filter."""

    action: Literal["replay"]
    filter: BulkActionFilter
    name: str | None = Field(
        default=None,
        max_length=255,
    )
    target_region: str | None = Field(
        default=None,
        alias="targetRegion",
    )


class ReplayByRunIdsBody(_ApiModel):
    """Replay runs by explicit IDs."""

    action: Literal["replay"]
    run_ids: list[str] = Field(
        ...,
        min_length=1,
        max_length=500,
        alias="runIds",
    )
    name: str | None = Field(
        default=None,
        max_length=255,
    )
    target_region: str | None = Field(
        default=None,
        alias="targetRegion",
    )


CreateBulkActionRequestBody = TypeAdapter(
    CancelByFilterBody | CancelByRunIdsBody | ReplayByFilterBody | ReplayByRunIdsBody
)
"""TypeAdapter for the oneOf bulk action request body."""


class CreateBulkActionResponse(_ApiModel):
    """Response from creating a bulk action."""

    id: str = Field(
        ...,
        examples=["bulk_1234"],
    )


class AbortBulkActionResponse(_ApiModel):
    """Response from aborting a bulk action."""

    id: str = Field(
        ...,
        examples=["bulk_1234"],
    )


class BulkActionsPagination(_ApiModel):
    """Page cursors for bulk action listings."""

    next: str | None = None
    previous: str | None = None


class ListBulkActionsResult(_ApiModel):
    """A page of bulk actions."""

    data: list[BulkActionObject]
    pagination: BulkActionsPagination


__all__ = [
    "AbortBulkActionResponse",
    "BulkActionCounts",
    "BulkActionFilter",
    "BulkActionObject",
    "BulkActionStatus",
    "BulkActionType",
    "BulkActionsPagination",
    "CancelByFilterBody",
    "CancelByRunIdsBody",
    "CreateBulkActionRequestBody",
    "CreateBulkActionResponse",
    "ListBulkActionsResult",
    "ReplayByFilterBody",
    "ReplayByRunIdsBody",
]
