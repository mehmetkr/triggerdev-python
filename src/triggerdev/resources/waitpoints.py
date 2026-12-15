"""Waitpoints resource client."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.waitpoints import (
    CompleteWaitpointTokenRequest,
    CompleteWaitpointTokenResponse,
    CreateWaitpointTokenRequest,
    CreateWaitpointTokenResponse,
    ListWaitpointTokensResult,
    WaitpointTokenObject,
)

_List = list


def _build_waitpoints_filter_params(
    *,
    status: _List[str] | None = None,
    idempotency_key: str | None = None,
    tags: _List[str] | None = None,
    created_at_from: str | datetime | None = None,
    created_at_to: str | datetime | None = None,
    created_at_period: str | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if status is not None:
        params["filter[status]"] = ",".join(status)
    if idempotency_key is not None:
        params["filter[idempotencyKey]"] = idempotency_key
    if tags is not None:
        params["filter[tags]"] = ",".join(tags)
    if created_at_from is not None:
        val = created_at_from.isoformat() if isinstance(created_at_from, datetime) else created_at_from
        params["filter[createdAt][from]"] = val
    if created_at_to is not None:
        val = created_at_to.isoformat() if isinstance(created_at_to, datetime) else created_at_to
        params["filter[createdAt][to]"] = val
    if created_at_period is not None:
        params["filter[createdAt][period]"] = created_at_period
    if page_size is not None:
        params["page[size]"] = page_size
    if cursor_after is not None:
        params["page[after]"] = cursor_after
    if cursor_before is not None:
        params["page[before]"] = cursor_before

    return params


class Waitpoints(SyncAPIResource):
    """Methods for managing waitpoint tokens."""

    def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse:
        """Create a waitpoint token.

        Args:
            body: Optional token creation request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created waitpoint token response.
        """
        return self._request(
            "POST",
            "/api/v1/waitpoints/tokens",
            cast_to=CreateWaitpointTokenResponse,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
            timeout=timeout,
        )

    def list_tokens(
        self,
        *,
        status: _List[str] | None = None,
        idempotency_key: str | None = None,
        tags: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[WaitpointTokenObject]:
        """List waitpoint tokens with optional filters.

        Args:
            status: Filter by token status.
            idempotency_key: Filter by idempotency key.
            tags: Filter by tags.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of waitpoint token objects.
        """
        params = _build_waitpoints_filter_params(
            status=status,
            idempotency_key=idempotency_key,
            tags=tags,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/waitpoints/tokens",
            cast_to=ListWaitpointTokensResult,
            params=params or None,
            timeout=timeout,
        )
        return SyncCursorPage[WaitpointTokenObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_tokens(
                status=status,
                idempotency_key=idempotency_key,
                tags=tags,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def complete_token_callback(
        self,
        waitpoint_id: str,
        callback_hash: str,
        *,
        body: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token via its callback URL.

        Args:
            waitpoint_id: The waitpoint token identifier.
            callback_hash: The callback authentication hash.
            body: Optional payload to pass to the waitpoint.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/callback/{quote(callback_hash)}",
            cast_to=CompleteWaitpointTokenResponse,
            body=body,
            auth_required=False,
            timeout=timeout,
        )

    def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token.

        Args:
            waitpoint_id: The waitpoint token identifier.
            body: Optional completion request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/complete",
            cast_to=CompleteWaitpointTokenResponse,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
            timeout=timeout,
        )

    def retrieve_token(
        self,
        waitpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WaitpointTokenObject:
        """Retrieve a waitpoint token by ID.

        Args:
            waitpoint_id: The waitpoint token identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The waitpoint token object.
        """
        return self._request(
            "GET",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}",
            cast_to=WaitpointTokenObject,
            timeout=timeout,
        )


class AsyncWaitpoints(AsyncAPIResource):
    """Async methods for managing waitpoint tokens."""

    async def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse:
        """Create a waitpoint token.

        Args:
            body: Optional token creation request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The created waitpoint token response.
        """
        return await self._request(
            "POST",
            "/api/v1/waitpoints/tokens",
            cast_to=CreateWaitpointTokenResponse,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
            timeout=timeout,
        )

    async def list_tokens(
        self,
        *,
        status: _List[str] | None = None,
        idempotency_key: str | None = None,
        tags: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[WaitpointTokenObject]:
        """List waitpoint tokens with optional filters.

        Args:
            status: Filter by token status.
            idempotency_key: Filter by idempotency key.
            tags: Filter by tags.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of waitpoint token objects.
        """
        params = _build_waitpoints_filter_params(
            status=status,
            idempotency_key=idempotency_key,
            tags=tags,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/waitpoints/tokens",
            cast_to=ListWaitpointTokensResult,
            params=params or None,
            timeout=timeout,
        )
        return AsyncCursorPage[WaitpointTokenObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_tokens(
                status=status,
                idempotency_key=idempotency_key,
                tags=tags,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def complete_token_callback(
        self,
        waitpoint_id: str,
        callback_hash: str,
        *,
        body: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token via its callback URL.

        Args:
            waitpoint_id: The waitpoint token identifier.
            callback_hash: The callback authentication hash.
            body: Optional payload to pass to the waitpoint.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return await self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/callback/{quote(callback_hash)}",
            cast_to=CompleteWaitpointTokenResponse,
            body=body,
            auth_required=False,
            timeout=timeout,
        )

    async def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token.

        Args:
            waitpoint_id: The waitpoint token identifier.
            body: Optional completion request body.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return await self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/complete",
            cast_to=CompleteWaitpointTokenResponse,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
            timeout=timeout,
        )

    async def retrieve_token(
        self,
        waitpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WaitpointTokenObject:
        """Retrieve a waitpoint token by ID.

        Args:
            waitpoint_id: The waitpoint token identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The waitpoint token object.
        """
        return await self._request(
            "GET",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}",
            cast_to=WaitpointTokenObject,
            timeout=timeout,
        )
