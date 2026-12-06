"""Batch resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field, JsonValue

from triggerdev._models import _ApiModel

BatchStatus = Literal[
    "PENDING",
    "PROCESSING",
    "COMPLETED",
    "PARTIAL_FAILED",
    "ABORTED",
]
"""Current status of a batch."""


class BatchErrorItem(_ApiModel):
    """Error detail for a failed item in a batch."""

    index: int | None = None
    task_identifier: str | None = Field(
        default=None,
        alias="taskIdentifier",
    )
    error: dict[str, JsonValue] | None = None
    error_code: str | None = Field(
        default=None,
        alias="errorCode",
    )


class BatchObject(_ApiModel):
    """A batch retrieved from the API."""

    id: str | None = None
    status: BatchStatus | None = None
    idempotency_key: str | None = Field(
        default=None,
        alias="idempotencyKey",
    )
    created_at: AwareDatetime | None = Field(
        default=None,
        alias="createdAt",
    )
    updated_at: AwareDatetime | None = Field(
        default=None,
        alias="updatedAt",
    )
    run_count: int | None = Field(
        default=None,
        alias="runCount",
    )
    runs: list[str] | None = None
    successful_run_count: int | None = Field(
        default=None,
        alias="successfulRunCount",
    )
    failed_run_count: int | None = Field(
        default=None,
        alias="failedRunCount",
    )
    errors: list[BatchErrorItem] | None = None


class BatchResultUsage(_ApiModel):
    """Usage stats for a single run result."""

    duration_ms: float | None = Field(
        default=None,
        alias="durationMs",
    )


class BatchResultItem(_ApiModel):
    """Execution result for one run in a batch."""

    ok: bool
    id: str
    output: str | None = None
    output_type: str | None = Field(
        default=None,
        alias="outputType",
    )
    error: dict[str, JsonValue] | None = None
    usage: BatchResultUsage | None = None
    task_identifier: str | None = Field(
        default=None,
        alias="taskIdentifier",
    )


class BatchResultsResponse(_ApiModel):
    """Results for all runs in a batch."""

    id: str | None = None
    items: list[BatchResultItem] | None = None


__all__ = [
    "BatchErrorItem",
    "BatchObject",
    "BatchResultItem",
    "BatchResultUsage",
    "BatchResultsResponse",
    "BatchStatus",
]
