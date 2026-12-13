"""Concurrency-limit resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field, model_validator

from triggerdev._models import _ApiModel

ConcurrencyLimitAction = Literal["pause", "resume"]


class ConcurrencyLimitBounds(_ApiModel):
    """Concurrency bound with current, base, override, and overriddenAt."""

    current: int | None = None
    base: int | None = None
    override: int | None = None
    overridden_at: AwareDatetime | None = Field(
        default=None,
        alias="overriddenAt",
    )


class ConcurrencyLimitKeyBounds(_ApiModel):
    """Per-key concurrency bound with current, base, override, and expiresAt."""

    current: int | None = None
    base: int | None = None
    override: int | None = None
    expires_at: AwareDatetime | None = Field(
        default=None,
        alias="expiresAt",
    )


class ConcurrencyLimitObject(_ApiModel):
    """A concurrency limit row."""

    id: str
    name: str
    per_key: ConcurrencyLimitBounds = Field(alias="perKey")
    total: ConcurrencyLimitBounds
    running: int
    queued: int
    paused: bool | None = None


class ConcurrencyLimitKeyObject(_ApiModel):
    """A concurrency limit's view for one concurrencyKey."""

    name: str
    concurrency_key: str = Field(alias="concurrencyKey")
    per_key: ConcurrencyLimitKeyBounds = Field(alias="perKey")
    running: int
    paused: bool


class OverrideConcurrencyLimitBoundsRequestBody(_ApiModel):
    """Body for POST /api/v1/concurrency-limits/{name}/override (limit bounds)."""

    per_key: int | None = Field(
        default=None,
        alias="perKey",
        ge=0,
        le=100000,
    )
    total: int | None = Field(
        default=None,
        ge=0,
        le=100000,
    )

    @model_validator(mode="after")
    def _at_least_one_bound(self) -> OverrideConcurrencyLimitBoundsRequestBody:
        if self.per_key is None and self.total is None:
            msg = "At least one of perKey or total must be provided"
            raise ValueError(msg)
        return self


class OverrideConcurrencyLimitKeyRequestBody(_ApiModel):
    """Body for POST /api/v1/concurrency-limits/{name}/override (per-key cap)."""

    concurrency_key: str = Field(alias="concurrencyKey")
    per_key: int = Field(
        alias="perKey",
        ge=0,
        le=100000,
    )
    ttl: str | int | None = None


class PauseConcurrencyLimitRequestBody(_ApiModel):
    """Body for POST /api/v1/concurrency-limits/{name}/pause."""

    action: ConcurrencyLimitAction


class ResetConcurrencyLimitRequestBody(_ApiModel):
    """Body for POST /api/v1/concurrency-limits/{name}/reset."""

    concurrency_key: str | None = Field(
        default=None,
        alias="concurrencyKey",
    )


class ConcurrencyLimitsPagination(_ApiModel):
    """Offset-based pagination for concurrency-limit listings."""

    current_page: int | None = Field(
        default=None,
        alias="currentPage",
    )
    total_pages: int | None = Field(
        default=None,
        alias="totalPages",
    )
    count: int | None = None


class ListConcurrencyLimitsResult(_ApiModel):
    """A page of concurrency limits."""

    data: list[ConcurrencyLimitObject] | None = None
    pagination: ConcurrencyLimitsPagination | None = None


__all__ = [
    "ConcurrencyLimitAction",
    "ConcurrencyLimitBounds",
    "ConcurrencyLimitKeyBounds",
    "ConcurrencyLimitKeyObject",
    "ConcurrencyLimitObject",
    "ConcurrencyLimitsPagination",
    "ListConcurrencyLimitsResult",
    "OverrideConcurrencyLimitBoundsRequestBody",
    "OverrideConcurrencyLimitKeyRequestBody",
    "PauseConcurrencyLimitRequestBody",
    "ResetConcurrencyLimitRequestBody",
]
