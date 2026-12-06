"""Session resource types."""

from __future__ import annotations

from pydantic import AwareDatetime, Field, JsonValue

from triggerdev._models import _ApiModel


class SessionTriggerConfig(_ApiModel):
    """Trigger options applied to every run a session schedules."""

    base_payload: dict[str, JsonValue] = Field(
        ...,
        alias="basePayload",
    )
    machine: str | None = Field(
        default=None,
        examples=["small-1x"],
    )
    queue: str | None = Field(
        default=None,
        max_length=128,
    )
    tags: list[str] | None = Field(
        default=None,
        max_length=5,
    )
    max_attempts: int | None = Field(
        default=None,
        ge=1,
        le=10,
        alias="maxAttempts",
    )
    max_duration: int | None = Field(
        default=None,
        ge=1,
        alias="maxDuration",
    )
    lock_to_version: str | None = Field(
        default=None,
        alias="lockToVersion",
    )
    region: str | None = None
    idle_timeout_in_seconds: int | None = Field(
        default=None,
        ge=1,
        le=3600,
        alias="idleTimeoutInSeconds",
    )


class SessionObject(_ApiModel):
    """A session row."""

    id: str = Field(
        ...,
        examples=["session_abc123"],
    )
    external_id: str | None = Field(
        default=None,
        alias="externalId",
    )
    type: str = Field(
        ...,
        examples=["chat.agent"],
    )
    task_identifier: str = Field(
        ...,
        alias="taskIdentifier",
        examples=["my-chat"],
    )
    trigger_config: SessionTriggerConfig | None = Field(
        default=None,
        alias="triggerConfig",
    )
    current_run_id: str | None = Field(
        default=None,
        alias="currentRunId",
    )
    tags: list[str]
    metadata: dict[str, JsonValue] | None = None
    closed_at: AwareDatetime | None = Field(
        default=None,
        alias="closedAt",
    )
    closed_reason: str | None = Field(
        default=None,
        alias="closedReason",
    )
    expires_at: AwareDatetime | None = Field(
        default=None,
        alias="expiresAt",
    )
    created_at: AwareDatetime = Field(
        ...,
        alias="createdAt",
    )
    updated_at: AwareDatetime = Field(
        ...,
        alias="updatedAt",
    )


class CreateSessionRequestBody(_ApiModel):
    """Body for POST /api/v1/sessions."""

    type: str = Field(
        ...,
        min_length=1,
        max_length=64,
        examples=["chat.agent"],
    )
    task_identifier: str = Field(
        ...,
        min_length=1,
        max_length=128,
        alias="taskIdentifier",
    )
    trigger_config: SessionTriggerConfig = Field(
        ...,
        alias="triggerConfig",
    )
    external_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=256,
        alias="externalId",
    )
    tags: list[str] | None = Field(
        default=None,
        max_length=10,
    )
    metadata: dict[str, JsonValue] | None = None
    expires_at: AwareDatetime | None = Field(
        default=None,
        alias="expiresAt",
    )


class CreatedSessionResponseBody(SessionObject):
    """Response from creating a session (extends SessionObject)."""

    run_id: str = Field(
        ...,
        alias="runId",
        examples=["run_def456"],
    )
    public_access_token: str = Field(
        ...,
        alias="publicAccessToken",
    )
    is_cached: bool = Field(
        ...,
        alias="isCached",
    )


class UpdateSessionRequestBody(_ApiModel):
    """Body for PATCH /api/v1/sessions/{session}."""

    tags: list[str] | None = None
    metadata: dict[str, JsonValue] | None = None
    external_id: str | None = Field(
        default=None,
        alias="externalId",
    )


class CloseSessionRequestBody(_ApiModel):
    """Body for POST /api/v1/sessions/{session}/close."""

    reason: str | None = Field(
        default=None,
        max_length=256,
    )


class SessionsPagination(_ApiModel):
    """Page cursors for session listings."""

    next: str | None = None
    previous: str | None = None


class ListSessionsResult(_ApiModel):
    """A page of sessions."""

    data: list[SessionObject] | None = None
    pagination: SessionsPagination | None = None


__all__ = [
    "CloseSessionRequestBody",
    "CreateSessionRequestBody",
    "CreatedSessionResponseBody",
    "ListSessionsResult",
    "SessionObject",
    "SessionTriggerConfig",
    "SessionsPagination",
    "UpdateSessionRequestBody",
]
