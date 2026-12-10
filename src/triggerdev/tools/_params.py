"""Tool parameter models for AI agent consumption.

These models use plain BaseModel (not _ApiModel) to produce
snake_case JSON Schema without alias interference.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TriggerTaskParams(BaseModel):
    task_id: str = Field(description="The task identifier to trigger.")
    payload: dict[str, Any] = Field(
        default_factory=dict,
        description="JSON payload to send to the task.",
    )


class BatchTriggerTaskParams(BaseModel):
    task_id: str = Field(description="The task identifier to trigger.")
    items: list[dict[str, Any]] = Field(
        description="List of items, each containing a payload for one run.",
    )


class ListRunsParams(BaseModel):
    status: list[str] | None = Field(
        default=None,
        description=(
            "Filter by run status. "
            "Valid values: QUEUED, EXECUTING, REATTEMPTING, "
            "FROZEN, COMPLETED, CANCELED, FAILED, "
            "CRASHED, INTERRUPTED, SYSTEM_FAILURE, "
            "DELAYED, EXPIRED, TIMED_OUT, WAITING_ON_DEPLOY."
        ),
    )
    task_identifier: list[str] | None = Field(
        default=None,
        description="Filter by task identifier.",
    )
    tag: list[str] | None = Field(
        default=None,
        description="Filter by tags attached to runs.",
    )
    page_size: int | None = Field(
        default=None,
        description="Number of runs to return per page.",
    )


class GetRunParams(BaseModel):
    run_id: str = Field(description="The run identifier.")


class GetRunResultParams(BaseModel):
    run_id: str = Field(description="The run identifier.")


class CancelRunParams(BaseModel):
    run_id: str = Field(description="The run identifier to cancel.")


class ReplayRunParams(BaseModel):
    run_id: str = Field(description="The run identifier to replay.")


class ListSchedulesParams(BaseModel):
    per_page: int | None = Field(
        default=None,
        description="Number of schedules to return per page.",
    )


class CreateScheduleParams(BaseModel):
    task: str = Field(description="The task identifier to schedule.")
    cron: str = Field(description="Cron expression (e.g. '0 * * * *' for hourly).")
    deduplication_key: str = Field(
        description="Unique key to prevent duplicate schedules.",
    )
    external_id: str | None = Field(
        default=None,
        description="Optional external identifier for your own tracking.",
    )


class DeleteScheduleParams(BaseModel):
    schedule_id: str = Field(description="The schedule identifier to delete.")
