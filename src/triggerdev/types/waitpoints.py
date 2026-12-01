"""Waitpoint resource types."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import AwareDatetime, Field

from triggerdev._models import _ApiModel

WaitpointTokenStatus = Literal["WAITING", "COMPLETED", "TIMED_OUT"]
"""Current status of a waitpoint token."""


class WaitpointTokenObject(_ApiModel):
    """A waitpoint token."""

    id: str = Field(
        ...,
        examples=["waitpoint_abc123"],
    )
    url: str
    status: WaitpointTokenStatus
    idempotency_key: str | None = Field(
        default=None,
        alias="idempotencyKey",
    )
    idempotency_key_expires_at: AwareDatetime | None = Field(
        default=None,
        alias="idempotencyKeyExpiresAt",
    )
    timeout_at: AwareDatetime | None = Field(
        default=None,
        alias="timeoutAt",
    )
    completed_at: AwareDatetime | None = Field(
        default=None,
        alias="completedAt",
    )
    output: str | None = None
    output_type: str | None = Field(
        default=None,
        alias="outputType",
    )
    output_is_error: bool | None = Field(
        default=None,
        alias="outputIsError",
    )
    tags: list[str]
    created_at: AwareDatetime = Field(
        ...,
        alias="createdAt",
    )


class CreateWaitpointTokenRequest(_ApiModel):
    """Body for POST /api/v1/waitpoints/tokens."""

    idempotency_key: str | None = Field(
        default=None,
        alias="idempotencyKey",
    )
    idempotency_key_ttl: str | None = Field(
        default=None,
        alias="idempotencyKeyTTL",
    )
    timeout: str | None = None
    tags: str | list[str] | None = None


class CreateWaitpointTokenResponse(_ApiModel):
    """Response from creating a waitpoint token."""

    id: str = Field(
        ...,
        examples=["waitpoint_abc123"],
    )
    is_cached: bool = Field(
        ...,
        alias="isCached",
    )
    url: str


class CompleteWaitpointTokenRequest(_ApiModel):
    """Body for POST /api/v1/waitpoints/tokens/{id}/complete."""

    data: Any = None


class CompleteWaitpointTokenResponse(_ApiModel):
    """Response from completing a waitpoint token."""

    success: bool


class WaitpointsPagination(_ApiModel):
    """Page cursors for waitpoint token listings."""

    next: str | None = None
    previous: str | None = None


class ListWaitpointTokensResult(_ApiModel):
    """A page of waitpoint tokens."""

    data: list[WaitpointTokenObject]
    pagination: WaitpointsPagination


__all__ = [
    "CompleteWaitpointTokenRequest",
    "CompleteWaitpointTokenResponse",
    "CreateWaitpointTokenRequest",
    "CreateWaitpointTokenResponse",
    "ListWaitpointTokensResult",
    "WaitpointTokenObject",
    "WaitpointTokenStatus",
    "WaitpointsPagination",
]
