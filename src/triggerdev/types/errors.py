"""Error group resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field

from triggerdev._models import _ApiModel

ErrorObjectStatus = Literal["unresolved", "resolved", "ignored"]
"""Error group triage status."""


class ErrorObject(_ApiModel):
    """A grouped error."""

    id: str = Field(
        ...,
        examples=["error_8f3b2a1c9d4e5f60"],
    )
    fingerprint: str
    task_identifier: str = Field(
        ...,
        alias="taskIdentifier",
    )
    error_type: str = Field(
        ...,
        alias="errorType",
    )
    error_message: str = Field(
        ...,
        alias="errorMessage",
    )
    status: ErrorObjectStatus
    count: int
    first_seen: AwareDatetime = Field(
        ...,
        alias="firstSeen",
    )
    last_seen: AwareDatetime = Field(
        ...,
        alias="lastSeen",
    )
    affected_versions: list[str] = Field(
        ...,
        alias="affectedVersions",
    )
    resolved_at: AwareDatetime | None = Field(
        default=None,
        alias="resolvedAt",
    )
    resolved_in_version: str | None = Field(
        default=None,
        alias="resolvedInVersion",
    )
    resolved_by: str | None = Field(
        default=None,
        alias="resolvedBy",
    )
    ignored_at: AwareDatetime | None = Field(
        default=None,
        alias="ignoredAt",
    )
    ignored_until: AwareDatetime | None = Field(
        default=None,
        alias="ignoredUntil",
    )
    ignored_reason: str | None = Field(
        default=None,
        alias="ignoredReason",
    )
    ignored_by_user_id: str | None = Field(
        default=None,
        alias="ignoredByUserId",
    )
    ignored_until_occurrence_rate: float | None = Field(
        default=None,
        alias="ignoredUntilOccurrenceRate",
    )
    ignored_until_total_occurrences: int | None = Field(
        default=None,
        alias="ignoredUntilTotalOccurrences",
    )


class ErrorListItem(_ApiModel):
    """An error group in a listing."""

    id: str = Field(
        ...,
        examples=["error_8f3b2a1c9d4e5f60"],
    )
    fingerprint: str
    task_identifier: str = Field(
        ...,
        alias="taskIdentifier",
    )
    error_type: str = Field(
        ...,
        alias="errorType",
    )
    error_message: str = Field(
        ...,
        alias="errorMessage",
    )
    status: ErrorObjectStatus
    count: int
    first_seen: AwareDatetime = Field(
        ...,
        alias="firstSeen",
    )
    last_seen: AwareDatetime = Field(
        ...,
        alias="lastSeen",
    )
    resolved_at: AwareDatetime | None = Field(
        default=None,
        alias="resolvedAt",
    )
    ignored_until: AwareDatetime | None = Field(
        default=None,
        alias="ignoredUntil",
    )


class ResolveErrorBody(_ApiModel):
    """Body for POST /api/v1/errors/{id}/resolve."""

    resolved_in_version: str | None = Field(
        default=None,
        alias="resolvedInVersion",
    )


class IgnoreErrorBody(_ApiModel):
    """Body for POST /api/v1/errors/{id}/ignore."""

    duration: int | None = None
    occurrence_rate: float | None = Field(
        default=None,
        alias="occurrenceRate",
    )
    total_occurrences: int | None = Field(
        default=None,
        alias="totalOccurrences",
    )
    reason: str | None = None


class ErrorsPagination(_ApiModel):
    """Page cursors for error listings."""

    next: str | None = None
    previous: str | None = None


class ListErrorsResult(_ApiModel):
    """A page of error groups."""

    data: list[ErrorListItem] | None = None
    pagination: ErrorsPagination | None = None


__all__ = [
    "ErrorListItem",
    "ErrorObject",
    "ErrorObjectStatus",
    "ErrorsPagination",
    "IgnoreErrorBody",
    "ListErrorsResult",
    "ResolveErrorBody",
]
