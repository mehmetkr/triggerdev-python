"""Concurrency-limits resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncOffsetPage, SyncOffsetPage
from triggerdev._url import quote
from triggerdev.types.concurrency_limits import (
    ConcurrencyLimitKeyObject,
    ConcurrencyLimitObject,
    ListConcurrencyLimitsResult,
)


def _validate_override_args(
    *,
    concurrency_key: str | None,
    per_key: int | None,
    total: int | None,
) -> None:
    if concurrency_key is not None:
        if total is not None:
            msg = "total cannot be provided with concurrency_key (per-key cap schema excludes it)"
            raise ValueError(msg)
        if per_key is None:
            msg = "per_key is required when concurrency_key is provided"
            raise ValueError(msg)
    elif per_key is None and total is None:
        msg = "at least one of per_key or total must be provided"
        raise ValueError(msg)


class ConcurrencyLimits(SyncAPIResource):
    """Methods for managing concurrency limits."""

    def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncOffsetPage[ConcurrencyLimitObject]:
        """List concurrency limits with optional pagination.

        Args:
            page: Page number (1-based).
            per_page: Number of limits per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of concurrency limit objects.
        """
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = self._request(
            "GET",
            "/api/v1/concurrency-limits",
            cast_to=ListConcurrencyLimitsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncOffsetPage[ConcurrencyLimitObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    def retrieve(
        self,
        name: str,
        *,
        concurrency_key: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Retrieve a concurrency limit by name, or a per-key view.

        Args:
            name: The limit's declared name.
            concurrency_key: If provided, return the per-key view instead.
            timeout: Override the client-level timeout for this request.

        Returns:
            The limit object, or the per-key view if concurrency_key is set.
        """
        path = f"/api/v1/concurrency-limits/{quote(name)}"
        if concurrency_key is not None:
            return self._request(
                "GET",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                params={"concurrencyKey": concurrency_key},
                timeout=timeout,
            )
        return self._request("GET", path, cast_to=ConcurrencyLimitObject, timeout=timeout)

    def override(
        self,
        name: str,
        *,
        per_key: int | None = None,
        total: int | None = None,
        concurrency_key: str | None = None,
        ttl: str | int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Override a concurrency limit's bounds, or a per-key cap.

        Args:
            name: The limit's declared name.
            per_key: Per-key concurrency cap.
            total: Total concurrency cap (not allowed with concurrency_key).
            concurrency_key: Override for this key only (makes per_key required).
            ttl: Duration for per-key override (e.g. "7d" or seconds).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated limit or per-key view.
        """
        _validate_override_args(concurrency_key=concurrency_key, per_key=per_key, total=total)
        path = f"/api/v1/concurrency-limits/{quote(name)}/override"
        if concurrency_key is not None:
            body: dict[str, Any] = {"concurrencyKey": concurrency_key, "perKey": per_key}
            if ttl is not None:
                body["ttl"] = ttl
            return self._request(
                "POST",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                body=body,
                timeout=timeout,
            )
        body_bounds: dict[str, Any] = {}
        if per_key is not None:
            body_bounds["perKey"] = per_key
        if total is not None:
            body_bounds["total"] = total
        return self._request(
            "POST",
            path,
            cast_to=ConcurrencyLimitObject,
            body=body_bounds,
            timeout=timeout,
        )

    def pause(
        self,
        name: str,
        *,
        action: Literal["pause", "resume"],
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject:
        """Pause or resume a concurrency limit.

        Args:
            name: The limit's declared name.
            action: Whether to pause or resume the limit.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated limit object.
        """
        return self._request(
            "POST",
            f"/api/v1/concurrency-limits/{quote(name)}/pause",
            cast_to=ConcurrencyLimitObject,
            body={"action": action},
            timeout=timeout,
        )

    def reset(
        self,
        name: str,
        *,
        concurrency_key: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Reset a concurrency limit or a per-key override.

        Args:
            name: The limit's declared name.
            concurrency_key: If provided, reset only this key's override.
            timeout: Override the client-level timeout for this request.

        Returns:
            The reset limit or per-key view.
        """
        path = f"/api/v1/concurrency-limits/{quote(name)}/reset"
        if concurrency_key is not None:
            return self._request(
                "POST",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                body={"concurrencyKey": concurrency_key},
                timeout=timeout,
            )
        return self._request("POST", path, cast_to=ConcurrencyLimitObject, body={}, timeout=timeout)


class AsyncConcurrencyLimits(AsyncAPIResource):
    """Async methods for managing concurrency limits."""

    async def list(
        self,
        *,
        page: int | None = None,
        per_page: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncOffsetPage[ConcurrencyLimitObject]:
        """List concurrency limits with optional pagination.

        Args:
            page: Page number (1-based).
            per_page: Number of limits per page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of concurrency limit objects.
        """
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if per_page is not None:
            params["perPage"] = per_page
        result = await self._request(
            "GET",
            "/api/v1/concurrency-limits",
            cast_to=ListConcurrencyLimitsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncOffsetPage[ConcurrencyLimitObject].from_response(
            data=result.data,
            current_page=pagination.current_page if pagination else None,
            total_pages=pagination.total_pages if pagination else None,
            count=pagination.count if pagination else None,
            make_next=lambda next_page: self.list(page=next_page, per_page=per_page),
        )

    async def retrieve(
        self,
        name: str,
        *,
        concurrency_key: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Retrieve a concurrency limit by name, or a per-key view.

        Args:
            name: The limit's declared name.
            concurrency_key: If provided, return the per-key view instead.
            timeout: Override the client-level timeout for this request.

        Returns:
            The limit object, or the per-key view if concurrency_key is set.
        """
        path = f"/api/v1/concurrency-limits/{quote(name)}"
        if concurrency_key is not None:
            return await self._request(
                "GET",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                params={"concurrencyKey": concurrency_key},
                timeout=timeout,
            )
        return await self._request("GET", path, cast_to=ConcurrencyLimitObject, timeout=timeout)

    async def override(
        self,
        name: str,
        *,
        per_key: int | None = None,
        total: int | None = None,
        concurrency_key: str | None = None,
        ttl: str | int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Override a concurrency limit's bounds, or a per-key cap.

        Args:
            name: The limit's declared name.
            per_key: Per-key concurrency cap.
            total: Total concurrency cap (not allowed with concurrency_key).
            concurrency_key: Override for this key only (makes per_key required).
            ttl: Duration for per-key override (e.g. "7d" or seconds).
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated limit or per-key view.
        """
        _validate_override_args(concurrency_key=concurrency_key, per_key=per_key, total=total)
        path = f"/api/v1/concurrency-limits/{quote(name)}/override"
        if concurrency_key is not None:
            body: dict[str, Any] = {"concurrencyKey": concurrency_key, "perKey": per_key}
            if ttl is not None:
                body["ttl"] = ttl
            return await self._request(
                "POST",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                body=body,
                timeout=timeout,
            )
        body_bounds: dict[str, Any] = {}
        if per_key is not None:
            body_bounds["perKey"] = per_key
        if total is not None:
            body_bounds["total"] = total
        return await self._request(
            "POST",
            path,
            cast_to=ConcurrencyLimitObject,
            body=body_bounds,
            timeout=timeout,
        )

    async def pause(
        self,
        name: str,
        *,
        action: Literal["pause", "resume"],
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject:
        """Pause or resume a concurrency limit.

        Args:
            name: The limit's declared name.
            action: Whether to pause or resume the limit.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated limit object.
        """
        return await self._request(
            "POST",
            f"/api/v1/concurrency-limits/{quote(name)}/pause",
            cast_to=ConcurrencyLimitObject,
            body={"action": action},
            timeout=timeout,
        )

    async def reset(
        self,
        name: str,
        *,
        concurrency_key: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ConcurrencyLimitObject | ConcurrencyLimitKeyObject:
        """Reset a concurrency limit or a per-key override.

        Args:
            name: The limit's declared name.
            concurrency_key: If provided, reset only this key's override.
            timeout: Override the client-level timeout for this request.

        Returns:
            The reset limit or per-key view.
        """
        path = f"/api/v1/concurrency-limits/{quote(name)}/reset"
        if concurrency_key is not None:
            return await self._request(
                "POST",
                path,
                cast_to=ConcurrencyLimitKeyObject,
                body={"concurrencyKey": concurrency_key},
                timeout=timeout,
            )
        return await self._request(
            "POST",
            path,
            cast_to=ConcurrencyLimitObject,
            body={},
            timeout=timeout,
        )
